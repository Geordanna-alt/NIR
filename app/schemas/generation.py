from pydantic import BaseModel, ConfigDict, Field


class GenerationRequest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    discipline_name: str = Field(..., min_length=1, max_length=200)
    specialization: str = Field(..., min_length=1, max_length=200)
    institute: str = Field(..., min_length=1, max_length=200)
    department: str = Field(..., min_length=1, max_length=200)
    total_hours: int = Field(default=144, ge=16, le=1000)
    lecture_hours: int = Field(default=32, ge=0)
    practice_hours: int = Field(default=32, ge=0)
    lab_hours: int = Field(default=0, ge=0)
    additional_context: str | None = None


class GenerationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    request_id: str
    status: str
    progress: float = 0.0
    result: dict | None = None
    error: str | None = None
