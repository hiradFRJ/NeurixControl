from __future__ import annotations
from typing import Any, Literal
from pydantic import BaseModel, Field

class CreateTaskRequest(BaseModel):
    task: str = Field(min_length=3, max_length=2000)

class TaskActionRequest(BaseModel):
    approval_id: str | None = None

class TaskSnapshot(BaseModel):
    id: str
    task: str
    status: Literal["running", "waiting_approval", "completed", "failed", "stopped"]
    result: str | None = None
    pending_action: dict[str, Any] | None = None
    steps: list[dict[str, Any]] = Field(default_factory=list)
