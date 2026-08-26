from pydantic import BaseModel, Field


class Question(BaseModel):
    id: str = Field(..., description="Normalized question id, e.g. '11a' for 11(a)")
    number: str = Field(..., description="Base question number, e.g. '11'")
    subpart: str | None = Field(default=None, description="Sub-part label, e.g. 'a'")
    display_label: str = Field(..., description="Human-readable label, e.g. '11(a)'")
    text: str = Field(..., description="Full question text as printed")
    order: int = Field(..., description="Position in the canonical printed order")
    page: int | None = Field(default=None, description="Page number in question paper")