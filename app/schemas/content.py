from pydantic import BaseModel, ConfigDict


class Lecture(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str
    content: str
    key_points: list[str]
    duration_minutes: int


class Practice(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str
    description: str
    tasks: list[str]
    duration_minutes: int


class LabWork(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str
    objective: str
    equipment: list[str]
    tasks: list[str]
    report_requirements: str
    duration_minutes: int
