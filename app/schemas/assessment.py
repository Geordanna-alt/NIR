from pydantic import BaseModel, ConfigDict


class AssessmentCriteria(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    competency_code: str
    form: str
    criteria: list[str]
    max_score: int
    passing_score: int
