from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


MIN_COURSE_YEAR = 1900
MAX_COURSE_YEAR = datetime.now().year + 1
ALLOWED_GRADES = {"A+", "A0", "B+", "B0", "C+", "C0", "D+", "D0", "F", "P", "NP"}


class Course(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    course_name: str = Field(..., min_length=1)
    year: str = Field(..., min_length=4, max_length=4)
    semester: str = Field(..., min_length=1)
    grade: str = Field(..., min_length=1)

    @field_validator("year")
    @classmethod
    def validate_year(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("year must be four digits")
        year = int(value)
        if year < MIN_COURSE_YEAR or year > MAX_COURSE_YEAR:
            raise ValueError(f"year must be between {MIN_COURSE_YEAR} and {MAX_COURSE_YEAR}")
        return value

    @field_validator("semester")
    @classmethod
    def validate_semester(cls, value: str) -> str:
        if value not in {"1", "2"}:
            raise ValueError("semester must be '1' or '2'")
        return value

    @field_validator("grade")
    @classmethod
    def validate_grade(cls, value: str) -> str:
        if value not in ALLOWED_GRADES:
            allowed = ", ".join(sorted(ALLOWED_GRADES))
            raise ValueError(f"grade must be one of: {allowed}")
        return value
