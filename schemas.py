from typing import Literal
from pydantic import BaseModel,Field
class ModeRequest(BaseModel): mode: Literal['manual','autopilot']
class MovementRequest(BaseModel):
    command: Literal['forward','backward','left','right','stop']
    speed: float=Field(default=0.5,ge=0.0,le=1.0)
