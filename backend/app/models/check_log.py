from sqlalchemy import Column, Integer, Boolean, DateTime, ForeignKey
from datetime import datetime

from app.core.database import Base


class CheckLog(Base):
    __tablename__ = "check_logs"

    id = Column(Integer, primary_key=True, index=True)
    monitor_id = Column(Integer, ForeignKey("monitors.id"))
    status = Column(Boolean)
    response_time = Column(Integer)
    checked_at = Column(DateTime, default=datetime.utcnow)

