
from pydantic import BaseModel, Field
from typing import List, Optional


class EventRequirements(BaseModel):
    customer_name: str
    event_type: str
    event_name: str
    event_date: str
    location: str
    guest_count: int = Field(gt=0)
    budget: float = Field(gt=0)
    preferred_style: str
    required_services: List[str]


class EventDraft(BaseModel):
    customer_name: Optional[str] = None
    event_type: Optional[str] = None
    event_name: Optional[str] = None
    event_date: Optional[str] = None
    location: Optional[str] = None
    guest_count: Optional[int] = None
    budget: Optional[float] = None
    preferred_style: Optional[str] = None
    required_services: Optional[List[str]] = None
