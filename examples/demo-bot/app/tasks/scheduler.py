"""Task scheduler for periodic jobs."""

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.tasks.jobs import scheduled_job

scheduler = AsyncIOScheduler()


def start_scheduler():
    """Start the scheduler with configured jobs."""
    
    # Add scheduled job with cron expression: 0 */6 * * *
    scheduler.add_job(
        scheduled_job,
        CronTrigger.from_crontab("0 */6 * * *"),
        id="main_job",
        replace_existing=True,
    )
    
    scheduler.start()
    print(f"Scheduler started with cron: 0 */6 * * *")


def stop_scheduler():
    """Stop the scheduler."""
    scheduler.shutdown()
