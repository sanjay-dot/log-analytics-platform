import pandas as pd
from sqlalchemy.orm import Session
from db_connection import engine, SessionLocal
from models import Base, LogEntry

def insert_logs(df: pd.DataFrame):
    Base.metadata.create_all(bind=engine)

    session: Session = SessionLocal()

    for _, row in df.iterrows():
        entry = LogEntry(
            timestamp=row["timestamp"],
            level=row["level"],
            service=row["service"],
            message=row["message"],
            response_time_ms=row["response_time_ms"],
            error_code=row["error_code"]
        )
        session.add(entry)

    session.commit()
    session.close()
    print("Inserted logs into logs.db")
