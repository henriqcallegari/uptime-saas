from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.schemas.project import ProjectCreate, ProjectOut
from app.models.project import Project
from app.core.deps import get_db, get_current_user

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", response_model=ProjectOut)
def create_project(
    data: ProjectCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    project = Project(name=data.name, user_id=user.id)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("", response_model=list[ProjectOut])
def list_projects(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    return db.query(Project).filter(Project.user_id == user.id).all()

