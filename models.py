from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class Headline(BaseModel):
    title: str
    url: str
    href: str
    source: str
    first_recorded: datetime = Field(default_factory=datetime.now)
    
    class Config:
        from_attributes = True