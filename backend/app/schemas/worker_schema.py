from pydantic import BaseModel
from typing import Optional

class WorkerCreateRequest(BaseModel):
    name: str
    worker_type: str
    capacity: int

class WorkerResponse(BaseModel):
    id: str
    status: str
    current_load: int
