from pydantic import BaseModel, ConfigDict


class EducationalProgram(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    code: str
    institute: str
    department: str
    specialization: str
    qualification: str
    form_of_study: str
    duration: str
    total_hours: int


class DisciplinePassport(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    discipline_name: str
    specialization: str
    institute: str
    department: str
    semester: int
    total_hours: int
    lecture_hours: int
    practice_hours: int
    lab_hours: int
    self_study_hours: int
    control_form: str
    competencies: list[str]
