import uuid
from datetime import datetime

from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Monitor(Base):
    __tablename__ = "monitors"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    url = Column(String, nullable=False)

    type = Column(String, default="http")
    interval = Column(Integer, default=60)

    project_id = Column(Integer, ForeignKey("projects.id"))

    project = relationship("Project", back_populates="monitors")

    public_token = Column(
        UUID(as_uuid=True),
        default=uuid.uuid4,
        unique=True,
        index=True
    )

    # ==========================
    # 🔔 CONTROLE DE INCIDENTES / ALERTAS
    # ==========================
    alert_enabled = Column(Boolean, default=True)
    failure_count = Column(Integer, default=0)
    is_down = Column(Boolean, default=False)
    down_since = Column(DateTime, nullable=True)
