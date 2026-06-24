from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Literal
import sys
from pathlib import Path

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from services.crawl_scheduler import (
    get_available_scripts,
    execute_crawl,
    get_crawl_logs,
    get_failed_jobs,
    scheduler_service,
)

crawl_router = APIRouter(prefix="/crawl", tags=["Crawl"])


# ──────────────────────────────────────────────
# Pydantic models
# ──────────────────────────────────────────────
class ScheduleRequest(BaseModel):
    script_name: str  # "crawl_fx", "crawl_all", etc.
    schedule_type: Literal["interval", "cron"]
    # interval fields
    interval_minutes: Optional[int] = None  # 5, 10, 30, 60, 360
    # cron fields
    day_of_week: Optional[str] = None  # "mon-fri", "mon,wed,fri", "*"
    hour: Optional[int] = None  # 0-23
    minute: Optional[int] = 0  # 0-59


# ──────────────────────────────────────────────
# Scripts endpoints
# ──────────────────────────────────────────────
@crawl_router.get("/scripts")
def list_scripts():
    """Get list of available crawl scripts in crawl/market/."""
    return get_available_scripts()


# ──────────────────────────────────────────────
# Manual crawl endpoints
# ──────────────────────────────────────────────
@crawl_router.post("/run/{script_name}")
def run_script(script_name: str):
    """Run a single crawl script manually."""
    scripts = get_available_scripts()
    valid_names = [s["name"] for s in scripts]

    if script_name not in valid_names:
        raise HTTPException(
            status_code=404,
            detail=f"Script '{script_name}' không tồn tại. Có: {valid_names}"
        )

    result = execute_crawl(script_name, trigger="manual")
    return result


@crawl_router.post("/run-all")
def run_all_scripts():
    """Run all available crawl scripts sequentially."""
    scripts = get_available_scripts()
    results = []

    for script in scripts:
        result = execute_crawl(script["name"], trigger="manual")
        results.append(result)

    total_data = sum(r["data_count"] for r in results)
    total_duration = sum(r["duration_seconds"] for r in results)
    success_count = sum(1 for r in results if r["status"] == "success")
    error_count = sum(1 for r in results if r["status"] == "error")

    return {
        "total_scripts": len(results),
        "success_count": success_count,
        "error_count": error_count,
        "total_data_count": total_data,
        "total_duration_seconds": round(total_duration, 2),
        "results": results,
    }


# ──────────────────────────────────────────────
# Schedule endpoints
# ──────────────────────────────────────────────
@crawl_router.get("/schedules")
def list_schedules():
    """Get all active scheduled jobs."""
    return scheduler_service.get_jobs()


@crawl_router.post("/schedule")
def create_schedule(req: ScheduleRequest):
    """Create a new scheduled crawl job."""
    # Validate script name
    scripts = get_available_scripts()
    valid_names = [s["name"] for s in scripts] + ["crawl_all"]

    if req.script_name not in valid_names:
        raise HTTPException(
            status_code=400,
            detail=f"Script '{req.script_name}' không hợp lệ."
        )

    if req.schedule_type == "interval":
        if not req.interval_minutes or req.interval_minutes < 1:
            raise HTTPException(
                status_code=400,
                detail="interval_minutes phải >= 1"
            )

        if req.script_name == "crawl_all":
            # Schedule all scripts
            results = []
            for script in scripts:
                result = scheduler_service.add_interval_job(
                    script["name"], req.interval_minutes
                )
                results.append(result)
            return {"jobs": results}
        else:
            return scheduler_service.add_interval_job(
                req.script_name, req.interval_minutes
            )

    elif req.schedule_type == "cron":
        if req.hour is None or req.hour < 0 or req.hour > 23:
            raise HTTPException(
                status_code=400,
                detail="hour phải từ 0-23"
            )

        day_of_week = req.day_of_week or "*"

        if req.script_name == "crawl_all":
            results = []
            for script in scripts:
                result = scheduler_service.add_cron_job(
                    script["name"], day_of_week, req.hour, req.minute or 0
                )
                results.append(result)
            return {"jobs": results}
        else:
            return scheduler_service.add_cron_job(
                req.script_name, day_of_week, req.hour, req.minute or 0
            )


@crawl_router.delete("/schedule/{job_id}")
def delete_schedule(job_id: str):
    """Delete a scheduled job."""
    success = scheduler_service.remove_job(job_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' không tìm thấy")
    return {"message": f"Đã xóa job {job_id}"}


@crawl_router.post("/schedule/{job_id}/pause")
def pause_schedule(job_id: str):
    """Pause a scheduled job."""
    success = scheduler_service.pause_job(job_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' không tìm thấy")
    return {"message": f"Đã tạm dừng job {job_id}"}


@crawl_router.post("/schedule/{job_id}/resume")
def resume_schedule(job_id: str):
    """Resume a paused job."""
    success = scheduler_service.resume_job(job_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' không tìm thấy")
    return {"message": f"Đã tiếp tục job {job_id}"}


# ──────────────────────────────────────────────
# Log endpoints
# ──────────────────────────────────────────────
@crawl_router.get("/logs")
def list_logs(limit: int = 50, skip: int = 0):
    """Get crawl logs from MongoDB (newest first)."""
    logs = get_crawl_logs(limit=limit, skip=skip)
    return logs


@crawl_router.get("/failed-jobs")
def list_failed_jobs(limit: int = 50, skip: int = 0):
    """Get failed job logs from MongoDB (newest first)."""
    jobs = get_failed_jobs(limit=limit, skip=skip)
    return jobs
