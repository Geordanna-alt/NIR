from app.schemas.assessment import AssessmentCriteria
from app.schemas.competency import Competency, LearningOutcome
from app.schemas.content import LabWork, Lecture, Practice
from app.schemas.generation import GenerationRequest, GenerationResponse
from app.schemas.program import DisciplinePassport, EducationalProgram

__all__ = [
    "EducationalProgram",
    "DisciplinePassport",
    "Competency",
    "LearningOutcome",
    "Lecture",
    "Practice",
    "LabWork",
    "AssessmentCriteria",
    "GenerationRequest",
    "GenerationResponse",
]
