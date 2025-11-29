from fastapi import APIRouter
from sqlalchemy.orm import Session
from src.database.db_connection import SessionLocal
from src.database.models import LogEntry
from src.analytics.analytics import (
    get_total_logs,
    get_total_errors,
    get_errors_by_service,
    get_response_time_stats,
    get_errors_over_time,
    get_logs_per_service,
    get_top_error_messages
)
from datetime import datetime

router = APIRouter()

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/logs")
def get_all_logs(limit: int = 100):
    db = SessionLocal()
    logs = db.query(LogEntry).limit(limit).all()
    return logs

@router.get("/logs/errors")
def get_error_logs():
    db = SessionLocal()
    logs = db.query(LogEntry).filter(LogEntry.level == "ERROR").all()
    return logs

@router.get("/logs/by-service")
def get_logs_by_service(service: str):
    db = SessionLocal()
    logs = db.query(LogEntry).filter(LogEntry.service == service).all()
    return logs

@router.get("/stats/errors-by-service")
def errors_by_service():
    db = SessionLocal()
    result = (
        db.query(LogEntry.service, LogEntry.level)
        .filter(LogEntry.level == "ERROR")
        .all()
    )
    # Convert to counts
    counts = {}
    for service, _ in result:
        counts[service] = counts.get(service, 0) + 1
    return counts

from src.analytics.analytics import (
    get_total_logs,
    get_total_errors,
    get_errors_by_service,
    get_response_time_stats,
    get_errors_over_time,
    get_logs_per_service,
    get_top_error_messages
)

@router.get("/stats/summary")
def stats_summary():
    db = SessionLocal()
    return {
        "total_logs": get_total_logs(db),
        "total_errors": get_total_errors(db),
    }

@router.get("/stats/errors-by-service")
def stats_errors_by_service():
    db = SessionLocal()
    return get_errors_by_service(db)

@router.get("/stats/response-time")
def stats_response_time():
    db = SessionLocal()
    return get_response_time_stats(db)

@router.get("/stats/errors-over-time")
def stats_errors_over_time():
    db = SessionLocal()
    return get_errors_over_time(db)

@router.get("/stats/logs-per-service")
def stats_logs_per_service():
    db = SessionLocal()
    return get_logs_per_service(db)

@router.get("/stats/top-errors")
def stats_top_errors():
    db = SessionLocal()
    return get_top_error_messages(db)


@router.get("/logs/search")
def search_logs(query: str):
    db = SessionLocal()
    logs = db.query(LogEntry).filter(LogEntry.message.ilike(f"%{query}%")).all()
    return logs

@router.get("/logs/filter")
def filter_logs(service=None, level=None, start=None, end=None):
    db = SessionLocal()
    q = db.query(LogEntry)

    if service:
        q = q.filter(LogEntry.service == service)

    if level:
        q = q.filter(LogEntry.level == level)

    if start:
        q = q.filter(LogEntry.timestamp >= datetime.fromisoformat(start))

    if end:
        q = q.filter(LogEntry.timestamp <= datetime.fromisoformat(end))

    return q.limit(5000).all()


@router.get("/logs/paginated")
def paginated_logs(page: int = 1, limit: int = 100):
    db = SessionLocal()

    offset = (page - 1) * limit

    logs = (
        db.query(LogEntry)
        .order_by(LogEntry.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "page": page,
        "limit": limit,
        "logs": logs
    }

