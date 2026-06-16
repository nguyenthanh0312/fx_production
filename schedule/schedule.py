from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path to import getLastest
sys.path.insert(0, str(Path(__file__).parent.parent / 'crawl' / 'getLastest'))

from getLastest import getLastest_EURUSD

def run_getlatest():
    """Chạy getLastest.py"""
    try:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 🚀 Bắt đầu thu thập dữ liệu...")
        data = asyncio.run(getLastest_EURUSD())
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ✅ Hoàn thành! Lấy được {len(data)} symbol")
        return data
    except Exception as e:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ❌ Lỗi: {e}")

def start_scheduler():
    """Khởi động scheduler"""
    scheduler = BackgroundScheduler()
    
    # Chạy mỗi ngày lúc 8h sáng
    scheduler.add_job(
        run_getlatest,
        CronTrigger(hour=8, minute=0, second=0),
        id='daily_getlatest',
        name='Thu thập dữ liệu mỗi ngày 8h sáng',
        replace_existing=True
    )
    
    scheduler.start()
    print("✅ Scheduler đã khởi động!")
    print("📅 Sẽ chạy lúc 8h sáng mỗi ngày")
    
    try:
        # Keep the scheduler running
        while True:
            pass
    except KeyboardInterrupt:
        print("\n⛔ Dừng scheduler...")
        scheduler.shutdown()

if __name__ == "__main__":
    start_scheduler()
