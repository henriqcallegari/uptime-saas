from pydantic import BaseModel

class MonitorCreate(BaseModel):
    name: str
    url: str
    type: str = "http"
    interval: int = 60

class MonitorOut(BaseModel):
    id: int
    name: str
    url: str
    type: str
    interval: int

    class Config:
        from_attributes = True

