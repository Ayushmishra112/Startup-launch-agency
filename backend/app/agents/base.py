from typing import Literal

from pydantic import BaseModel, Field


class BaseAgentInput(BaseModel):
    startup_idea: str = Field(min_length=10, max_length=5000)


class BaseAgentOutput(BaseModel):
    agent: str
    status: Literal["not_implemented"] = "not_implemented"
    message: str
