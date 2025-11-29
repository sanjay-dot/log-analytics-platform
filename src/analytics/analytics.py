import pandas as pd
from sqlalchemy.orm import Session
from src.database.models import LogEntry

# Utility: convert numpy to python types
def py(v):
    if hasattr(v, "item"):
        return v.item()  # converts numpy.int64 → int
    return v

# -------------------------------------------------------
# 1. Total logs
# -------------------------------------------------------
def get_total_logs(db: Session):
    return int(db.query(LogEntry).count())

# -------------------------------------------------------
# 2. Total errors
# -------------------------------------------------------
def get_total_errors(db: Session):
    return int(db.query(LogEntry).filter(LogEntry.level == "ERROR").count())

# -------------------------------------------------------
# 3. Errors by Service
# -------------------------------------------------------
def get_errors_by_service(db: Session):
    rows = (
        db.query(LogEntry.service, LogEntry.level)
        .filter(LogEntry.level == "ERROR")
        .all()
    )
    
    counts = {}
    for service, _ in rows:
        counts[service] = counts.get(service, 0) + 1
    
    # convert numpy ints to normal ints
    return {k: int(v) for k, v in counts.items()}

# -------------------------------------------------------
# 4. Response Time Statistics
# -------------------------------------------------------
def get_response_time_stats(db: Session):
    rows = db.query(LogEntry.response_time_ms).all()
    df = pd.DataFrame(rows, columns=["response_time_ms"])
    
    return {
        "min": py(df.response_time_ms.min()),
        "max": py(df.response_time_ms.max()),
        "avg": py(df.response_time_ms.mean()),
        "p90": py(df.response_time_ms.quantile(0.90)),
        "p95": py(df.response_time_ms.quantile(0.95)),
    }

# -------------------------------------------------------
# 5. Errors Over Time (Hourly)
# -------------------------------------------------------
def get_errors_over_time(db: Session):
    rows = db.query(LogEntry.timestamp, LogEntry.level).all()
    
    df = pd.DataFrame(rows, columns=["timestamp", "level"])
    
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["hour"] = df["timestamp"].dt.floor("H")
    
    error_df = df[df["level"] == "ERROR"]
    result = error_df.groupby("hour").size().reset_index(name="errors")
    
    # Convert numpy to Python types before returning
    return [
        {
            "hour": row["hour"].isoformat(),
            "errors": int(row["errors"])
        }
        for _, row in result.iterrows()
    ]

# -------------------------------------------------------
# 6. Logs per Service
# -------------------------------------------------------
def get_logs_per_service(db: Session):
    rows = db.query(LogEntry.service).all()
    
    counts = {}
    for (service,) in rows:
        counts[service] = counts.get(service, 0) + 1
    
    return {k: int(v) for k, v in counts.items()}

# -------------------------------------------------------
# 7. Top Error Messages
# -------------------------------------------------------
def get_top_error_messages(db: Session, limit=5):
    rows = db.query(LogEntry.message, LogEntry.level).filter(
        LogEntry.level == "ERROR"
    ).all()
    
    df = pd.DataFrame(rows, columns=["message", "level"])
    
    counts = df["message"].value_counts().head(limit)
    
    # Convert numpy types
    return {msg: int(cnt) for msg, cnt in counts.items()}
