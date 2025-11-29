from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, Integer, String, DateTime

Base = declarative_base()

class LogEntry(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime)
    level = Column(String)
    service = Column(String)
    message = Column(String)
    response_time_ms = Column(Integer)
    error_code = Column(String, nullable=True)
