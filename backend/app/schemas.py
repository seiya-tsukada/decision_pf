from typing import Any, Literal
from pydantic import BaseModel, Field

Decision = Literal["YES", "NO", "HOLD"]

class PackSummary(BaseModel):
    id: str
    name: str
    domain: str
    description: str
    criteria: list[dict[str, Any]]

class DecisionRequest(BaseModel):
    pack_id: str
    records: list[dict[str, Any]] = Field(min_length=1, max_length=500)
    criteria_overrides: dict[str, Any] = Field(default_factory=dict)

class DecisionItem(BaseModel):
    record_key: str
    decision: Decision
    score: int | None = None
    confidence: Literal["low", "medium", "high"] = "medium"
    reasoning: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    requires_human_review: bool = True

class DecisionResponse(BaseModel):
    run_id: str
    pack_id: str
    status: str
    total: int
    results: list[DecisionItem]

class ReviewRequest(BaseModel):
    human_verdict: Literal["ACCEPT", "REJECT", "NEEDS_CHANGES"]
    comment: str = ""
