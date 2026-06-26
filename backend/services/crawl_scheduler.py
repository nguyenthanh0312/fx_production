"""
Crawl Scheduler Service
- Manages APScheduler BackgroundScheduler
- Executes crawl scripts from crawl/market/
- Saves data to MongoDB (market_raw_data)
- Logs to MongoDB (crawl_logs / failed_jobs)
"""

import asyncio
import importlib
import sys
import traceback
import time
from pathlib import Path
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from zoneinfo import ZoneInfo
from pymongo import MongoClient, DESCENDING

# ──────────────────────────────────────────────
# Project root & path setup
# ──────────────────────────────────────────────
# Resolve project root dynamically based on Docker environment
if Path("/app").exists() and (Path("/app") / "services").exists():
    PROJECT_ROOT = Path("/app")
else:
    PROJECT_ROOT = Path(__file__).parent.parent.parent  # fx_production/

CRAWL_MARKET_DIR = PROJECT_ROOT / "crawl" / "market"

# Add paths for imports
sys.path.insert(0, str(PROJECT_ROOT))
if (PROJECT_ROOT / "database").exists():
    sys.path.insert(0, str(PROJECT_ROOT / "database"))

# ──────────────────────────────────────────────
# MongoDB connection (self-contained, no external import)
# ──────────────────────────────────────────────
import os
from pymongo import MongoClient

_mongo_host = os.environ.get("MONGO_HOST", "localhost")
_mongo_client = MongoClient(f"mongodb://admin:admin123@{_mongo_host}:27017/")
db = _mongo_client["fx_raw_data"]

# Collections
market_raw_collection = db["market_raw_data"]
crawl_logs_collection = db["crawl_logs"]
failed_jobs_collection = db["failed_jobs"]

# ──────────────────────────────────────────────
# Script metadata mapping
# ──────────────────────────────────────────────
SCRIPT_META = {
    "crawl_fx": {
        "display_name": "Forex (Tỷ giá)",
        "description": "Thu thập dữ liệu tỷ giá ngoại hối EUR/USD, GBP/USD, USD/JPY...",
        "asset_type": "forex",
        "icon": "💱",
        "save_type": "quote",
    },
    "crawl_dxy": {
        "display_name": "DXY (Chỉ số USD)",
        "description": "Thu thập chỉ số sức mạnh đô la Mỹ DXY",
        "asset_type": "index",
        "icon": "💵",
        "save_type": "index",
    },
    "crawl_gold": {
        "display_name": "Vàng (Gold)",
        "description": "Thu thập giá vàng thế giới XAU/USD",
        "asset_type": "commodity",
        "icon": "🥇",
        "save_type": "price",
    },
    "crawl_oil": {
        "display_name": "Dầu (Oil)",
        "description": "Thu thập giá dầu Brent và WTI",
        "asset_type": "commodity",
        "icon": "🛢️",
        "save_type": "price",
    },
    "crawl_ohlc_etl": {
        "display_name": "Cập nhật OHLC mới nhất (Crawl + ETL)",
        "description": "Thu thập dữ liệu OHLC từ Investing.com, lưu vào MongoDB, chạy ETL và đồng bộ sang TimescaleDB.",
        "asset_type": "ohlc",
        "icon": "⚡",
        "save_type": "ohlc",
    },
}

# Function name inside each crawl script (convention: crawl_{name} → function crawl_{name}())
SCRIPT_FUNC_MAP = {
    "crawl_fx": "crawl_fx",
    "crawl_dxy": "crawl_dxy",
    "crawl_gold": "crawl_gold",
    "crawl_oil": "crawl_oil",
    "crawl_ohlc_etl": "crawl_ohlc_etl",
}


def _get_event_loop():
    """Get or create an event loop for running async crawl functions."""
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            raise RuntimeError
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop


# ──────────────────────────────────────────────
# Data saving helpers
# ──────────────────────────────────────────────
def _save_crawl_data(script_name: str, data):
    """Save crawled data to MongoDB market_raw_data using appropriate method."""
    meta = SCRIPT_META.get(script_name, {})
    save_type = meta.get("save_type", "quote")

    if data is None:
        return 0

    if save_type == "quote":
        # forex: list of dicts with bid/ask
        if isinstance(data, list) and len(data) > 0:
            market_raw_collection.insert_many(data)
            return len(data)

    elif save_type == "price":
        # gold, oil: list of dicts with ask
        if isinstance(data, list) and len(data) > 0:
            market_raw_collection.insert_many(data)
            return len(data)

    elif save_type == "index":
        # DXY: single dict with price/change
        if isinstance(data, dict):
            market_raw_collection.insert_one(data)
            return 1

    elif save_type == "ohlc":
        # ohlc: list of dicts with historical ohlc format
        if isinstance(data, list) and len(data) > 0:
            db["historical_ohlc_data"].insert_many(data)
            return len(data)

    return 0


def _log_success(script_name: str, data_count: int, duration: float, trigger: str, job_id: str = None):
    """Log successful crawl to crawl_logs collection."""
    doc = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "script_name": script_name,
        "status": "success",
        "message": f"Thu thập {data_count} mục dữ liệu thành công",
        "data_count": data_count,
        "duration_seconds": round(duration, 2),
        "trigger": trigger,
        "job_id": job_id,
    }
    crawl_logs_collection.insert_one(doc)


def _log_failure(script_name: str, error: Exception, duration: float, trigger: str, job_id: str = None):
    """Log failed crawl to failed_jobs collection."""
    doc = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "script_name": script_name,
        "error_type": type(error).__name__,
        "error_message": str(error),
        "traceback": traceback.format_exc(),
        "trigger": trigger,
        "job_id": job_id,
    }
    failed_jobs_collection.insert_one(doc)

    # Also log to crawl_logs with error status for unified view
    crawl_logs_collection.insert_one({
        "timestamp": doc["timestamp"],
        "script_name": script_name,
        "status": "error",
        "message": f"Lỗi: {type(error).__name__}: {str(error)[:200]}",
        "data_count": 0,
        "duration_seconds": round(duration, 2),
        "trigger": trigger,
        "job_id": job_id,
    })


# ──────────────────────────────────────────────
# Core: Execute a crawl script
# ──────────────────────────────────────────────
def execute_crawl(script_name: str, trigger: str = "manual", job_id: str = None) -> dict:
    """
    Execute a single crawl script by name.
    Returns dict with status, data_count, duration, message.
    """
    start_time = time.time()

    try:
        # Dynamic import the crawl module
        module_path = CRAWL_MARKET_DIR / f"{script_name}.py"
        if not module_path.exists():
            raise FileNotFoundError(f"Script {script_name}.py không tồn tại")

        spec = importlib.util.spec_from_file_location(script_name, str(module_path))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        # Get the crawl function
        func_name = SCRIPT_FUNC_MAP.get(script_name, script_name)
        crawl_func = getattr(module, func_name)

        # Run the async function
        loop = _get_event_loop()
        data = loop.run_until_complete(crawl_func())

        duration = time.time() - start_time

        # Save to MongoDB
        data_count = _save_crawl_data(script_name, data)

        # Trigger ETL pipeline for crawl_ohlc_etl to TimescaleDB
        if script_name == "crawl_ohlc_etl" and data_count > 0:
            try:
                from etl.load.load_ohlc_to_postgres import run_etl_for_ohlc_data
                etl_count = run_etl_for_ohlc_data(data)
                print(f"ETL sync: {etl_count} records inserted/updated in TimescaleDB.")
            except Exception as etl_err:
                print(f"ETL pipeline run failed for crawl_ohlc_etl: {etl_err}")

        # Trigger ETL pipeline for manual crawlers (quotes) to TimescaleDB
        elif script_name in ["crawl_fx", "crawl_dxy", "crawl_gold", "crawl_oil"] and data_count > 0:
            try:
                from pipelines.market_quotes_etl_pipeline import run_market_quotes_etl
                quotes_count = run_market_quotes_etl(data)
                print(f"[Quotes ETL] Sync: {quotes_count} records inserted/updated in market_quotes.")
            except Exception as etl_err:
                print(f"[Quotes ETL] ❌ ETL pipeline run failed for {script_name}: {etl_err}")

        # Log success
        _log_success(script_name, data_count, duration, trigger, job_id)

        return {
            "status": "success",
            "script_name": script_name,
            "data_count": data_count,
            "duration_seconds": round(duration, 2),
            "message": f"Thu thập {data_count} mục dữ liệu thành công",
            "data": _serialize_data(data),
        }

    except Exception as e:
        duration = time.time() - start_time
        _log_failure(script_name, e, duration, trigger, job_id)
        return {
            "status": "error",
            "script_name": script_name,
            "data_count": 0,
            "duration_seconds": round(duration, 2),
            "message": f"Lỗi: {type(e).__name__}: {str(e)}",
            "data": None,
        }


def _serialize_data(data):
    """Serialize data for JSON response (remove ObjectId, etc)."""
    if data is None:
        return None
    if isinstance(data, dict):
        return {k: str(v) if k == "_id" else v for k, v in data.items()}
    if isinstance(data, list):
        return [{k: str(v) if k == "_id" else v for k, v in item.items()} for item in data]
    return data


# ──────────────────────────────────────────────
# Script discovery
# ──────────────────────────────────────────────
def get_available_scripts() -> list:
    """Scan crawl/market/ folder and return list of available scripts."""
    scripts = []
    if not CRAWL_MARKET_DIR.exists():
        return scripts

    for py_file in sorted(CRAWL_MARKET_DIR.glob("crawl_*.py")):
        name = py_file.stem  # e.g. "crawl_fx"
        meta = SCRIPT_META.get(name, {})
        scripts.append({
            "name": name,
            "filename": py_file.name,
            "display_name": meta.get("display_name", name),
            "description": meta.get("description", ""),
            "asset_type": meta.get("asset_type", "unknown"),
            "icon": meta.get("icon", "📊"),
        })

    return scripts


# ──────────────────────────────────────────────
# Log queries
# ──────────────────────────────────────────────
def get_crawl_logs(limit: int = 50, skip: int = 0) -> list:
    """Get recent crawl logs from MongoDB."""
    cursor = crawl_logs_collection.find(
        {}, {"_id": 0}
    ).sort("timestamp", DESCENDING).skip(skip).limit(limit)
    return list(cursor)


def get_failed_jobs(limit: int = 50, skip: int = 0) -> list:
    """Get recent failed jobs from MongoDB."""
    cursor = failed_jobs_collection.find(
        {}, {"_id": 0}
    ).sort("timestamp", DESCENDING).skip(skip).limit(limit)
    return list(cursor)


# ──────────────────────────────────────────────
def _execute_daily_ohlc_etl():
    """
    Daily job executing at 9:00 AM:
    1. Runs the getLastest_market() from crawl.getLastest.getLastest to scrape raw OHLC data.
    2. Saves the mapped raw data to MongoDB collection historical_ohlc_data.
    3. Runs the ETL pipeline from pipelines.ohlc_etl_pipeline to clean and sync to TimescaleDB.
    """
    print("[Daily Job] 🚀 Starting daily OHLC Crawl & ETL job...")
    import time
    start_time = time.time()
    try:
        # Step 1: Run the crawl using getLastest_market from crawl.getLastest.getLastest
        from crawl.getLastest.getLastest import getLastest_market
        loop = _get_event_loop()
        raw_data = loop.run_until_complete(getLastest_market())
        
        if not raw_data:
            raise ValueError("No data returned from getLastest_market")

        # Map to Vietnamese keys to match MongoDB format
        mapped_data = []
        for item in raw_data:
            raw_symbol = item.get("symbol")
            symbol = raw_symbol.replace("/", "_") if raw_symbol else ""
            mapped_item = {
                "symbol": symbol,
                "Ngày": item.get("date"),
                "Lần cuối": item.get("last"),
                "Mở": item.get("open"),
                "Cao": item.get("high"),
                "Thấp": item.get("low"),
                "KL": None,
                "% Thay đổi": item.get("change")
            }
            mapped_data.append(mapped_item)

        # Save raw data to MongoDB historical_ohlc_data collection
        db["historical_ohlc_data"].insert_many(mapped_data)
        data_count = len(mapped_data)
        print(f"[Daily Job] Step 1: Saved {data_count} raw records to MongoDB collection historical_ohlc_data.")

        # Step 2: Run the ETL pipeline from pipelines/ohlc_etl_pipeline.py
        from pipelines.ohlc_etl_pipeline import run_pipeline
        etl_count = run_pipeline()

        duration = time.time() - start_time
        # Log success to MongoDB logs
        _log_success("daily_ohlc_crawl_etl", data_count, duration, "scheduled", "daily_ohlc_crawl_etl")
        print(f"[Daily Job] ✅ Completed in {duration:.2f}s. Saved {data_count} to MongoDB. Loaded {etl_count} to TimescaleDB.")

    except Exception as e:
        duration = time.time() - start_time
        _log_failure("daily_ohlc_crawl_etl", e, duration, "scheduled", "daily_ohlc_crawl_etl")
        print(f"[Daily Job] ❌ Failed: {e}")


# ──────────────────────────────────────────────
# Scheduler class
# ──────────────────────────────────────────────
class CrawlSchedulerService:
    """Singleton service managing APScheduler for crawl jobs."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._scheduler = None
        return cls._instance

    def start(self):
        """Start the background scheduler."""
        if self._scheduler is None:
            self._scheduler = BackgroundScheduler()
        if not self._scheduler.running:
            self._scheduler.start()
            print("✅ CrawlSchedulerService started")
            
            # Register the daily job
            try:
                self.add_daily_ohlc_etl_job()
            except Exception as e:
                print(f"❌ Failed to auto-schedule daily OHLC job: {e}")

    def add_daily_ohlc_etl_job(self):
        """Register the daily 9:00 AM OHLC Crawl & ETL job."""
        job_id = "daily_ohlc_crawl_etl"
        self._scheduler.add_job(
            _execute_daily_ohlc_etl,
            CronTrigger(hour=9, minute=0, timezone=ZoneInfo("Asia/Ho_Chi_Minh")),
            id=job_id,
            name="Tự động thu thập & ETL OHLC (9h hàng ngày)",
            replace_existing=True,
        )
        print("⏰ Đã đăng ký lịch tự động thu thập & ETL OHLC vào 9:00 hàng ngày (múi giờ Asia/Ho_Chi_Minh)")

    def shutdown(self):
        """Shutdown the scheduler."""
        if self._scheduler and self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            print("⛔ CrawlSchedulerService stopped")

    def _scheduled_crawl(self, script_name: str, job_id: str):
        """Wrapper called by scheduler jobs."""
        print(f"[Scheduler] 🚀 Running {script_name} (job: {job_id})")
        result = execute_crawl(script_name, trigger="scheduled", job_id=job_id)
        print(f"[Scheduler] {'✅' if result['status'] == 'success' else '❌'} {script_name}: {result['message']}")

    def add_interval_job(self, script_name: str, minutes: int) -> dict:
        """Add an interval-based job."""
        job_id = f"interval_{script_name}_{minutes}m"

        self._scheduler.add_job(
            self._scheduled_crawl,
            IntervalTrigger(minutes=minutes),
            id=job_id,
            name=f"{script_name} mỗi {minutes} phút",
            args=[script_name, job_id],
            replace_existing=True,
        )

        job = self._scheduler.get_job(job_id)
        return {
            "job_id": job_id,
            "script_name": script_name,
            "type": "interval",
            "interval_minutes": minutes,
            "next_run_time": str(job.next_run_time) if job else None,
        }

    def add_cron_job(self, script_name: str, day_of_week: str, hour: int, minute: int = 0) -> dict:
        """Add a cron-based job."""
        job_id = f"cron_{script_name}_{day_of_week}_{hour}h{minute}m"

        self._scheduler.add_job(
            self._scheduled_crawl,
            CronTrigger(day_of_week=day_of_week, hour=hour, minute=minute, timezone=ZoneInfo("Asia/Ho_Chi_Minh")),
            id=job_id,
            name=f"{script_name} cron {day_of_week} {hour}:{minute:02d}",
            args=[script_name, job_id],
            replace_existing=True,
        )

        job = self._scheduler.get_job(job_id)
        return {
            "job_id": job_id,
            "script_name": script_name,
            "type": "cron",
            "day_of_week": day_of_week,
            "hour": hour,
            "minute": minute,
            "next_run_time": str(job.next_run_time) if job else None,
        }

    def remove_job(self, job_id: str) -> bool:
        """Remove a scheduled job."""
        try:
            self._scheduler.remove_job(job_id)
            return True
        except Exception:
            return False

    def pause_job(self, job_id: str) -> bool:
        """Pause a scheduled job."""
        try:
            self._scheduler.pause_job(job_id)
            return True
        except Exception:
            return False

    def resume_job(self, job_id: str) -> bool:
        """Resume a paused job."""
        try:
            self._scheduler.resume_job(job_id)
            return True
        except Exception:
            return False

    def get_jobs(self) -> list:
        """Get all scheduled jobs with their info."""
        if not self._scheduler:
            return []

        jobs = []
        for job in self._scheduler.get_jobs():
            trigger = job.trigger
            job_info = {
                "job_id": job.id,
                "name": job.name,
                "script_name": job.args[0] if job.args else None,
                "next_run_time": str(job.next_run_time) if job.next_run_time else "Paused",
                "is_paused": job.next_run_time is None,
            }

            # Determine type and extra info
            if isinstance(trigger, IntervalTrigger):
                job_info["type"] = "interval"
                job_info["interval_seconds"] = int(trigger.interval.total_seconds())
                job_info["interval_minutes"] = int(trigger.interval.total_seconds() / 60)
            elif isinstance(trigger, CronTrigger):
                job_info["type"] = "cron"
                # Extract cron fields
                fields = {f.name: str(f) for f in trigger.fields}
                job_info["day_of_week"] = fields.get("day_of_week", "*")
                job_info["hour"] = fields.get("hour", "*")
                job_info["minute"] = fields.get("minute", "0")
            else:
                job_info["type"] = "unknown"

            jobs.append(job_info)

        return jobs


# Global scheduler instance
scheduler_service = CrawlSchedulerService()
