from pydantic import BaseModel
from datetime import datetime

class CheckLogOut(BaseModel):
    status: str
    response_time: int
    created_at: datetime

    class Config:
        from_attributes = True

