from pydantic import BaseModel, ConfigDict


class Competency(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    description: str
    indicators: list[str]


class LearningOutcome(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    competency_code: str
    know: list[str]
    can: list[str]
    master: list[str]
