import uuid

from sqlalchemy import Column, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)

    public_token = Column(
        UUID(as_uuid=True),
        default=uuid.uuid4,
        unique=True,
        index=True
    )

    # 🔥 (opcional - já deixa preparado pro futuro)
    monitors = relationship("Monitor", back_populates="project")
