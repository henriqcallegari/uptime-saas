from app.core.database import engine, Base
from app.models import user
from app.models import user, project, monitor

def init_db():
    Base.metadata.create_all(bind=engine)

