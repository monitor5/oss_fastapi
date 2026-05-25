import json
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from pydantic import ValidationError

from model import Course, MIN_COURSE_YEAR

course_router = APIRouter()
DATA_FILE = Path(__file__).resolve().with_name("courses.json")


def load_courses() -> list[dict[str, str]]:
    if not DATA_FILE.exists():
        return []

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=500, detail="courses.json is not valid JSON") from exc
    except OSError as exc:
        raise HTTPException(status_code=500, detail="courses.json could not be read") from exc

    if not isinstance(data, list):
        raise HTTPException(status_code=500, detail="courses.json must contain a JSON list")

    try:
        return [Course.model_validate(course).model_dump() for course in data]
    except ValidationError as exc:
        raise HTTPException(status_code=500, detail="courses.json contains invalid course data") from exc


def save_courses(courses: list[dict[str, str]]) -> None:
    temp_file = DATA_FILE.with_suffix(".json.tmp")

    try:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        with temp_file.open("w", encoding="utf-8") as file:
            json.dump(courses, file, ensure_ascii=False, indent=2)
            file.write("\n")
        temp_file.replace(DATA_FILE)
    except OSError as exc:
        temp_file.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail="courses.json could not be saved") from exc


def validate_filter_value(name: str, value: str | None) -> None:
    if value is None:
        return

    try:
        if name == "year":
            Course(course_name="filter", year=value, semester="1", grade="P")
        elif name == "semester":
            Course(course_name="filter", year=str(MIN_COURSE_YEAR), semester=value, grade="P")
    except ValidationError as exc:
        message = exc.errors()[0]["msg"]
        raise HTTPException(status_code=422, detail=f"invalid {name}: {message}") from exc


@course_router.get("/courses")
async def retrieve_courses(
    year: str | None = Query(default=None, min_length=4, max_length=4),
    semester: str | None = Query(default=None),
) -> list[dict[str, str]]:
    validate_filter_value("year", year)
    validate_filter_value("semester", semester)
    courses = load_courses()

    if year is not None:
        courses = [course for course in courses if course.get("year") == year]
    if semester is not None:
        courses = [course for course in courses if course.get("semester") == semester]

    return courses


@course_router.get("/courses/storage")
async def retrieve_courses_storage() -> dict[str, str]:
    return {"file": str(DATA_FILE)}


@course_router.get("/courses/{course_index}")
async def retrieve_course(course_index: int) -> dict[str, str]:
    courses = load_courses()

    if course_index < 0 or course_index >= len(courses):
        raise HTTPException(status_code=404, detail="course does not exist")

    return courses[course_index]


@course_router.post("/courses")
async def add_course(course: Course) -> dict[str, object]:
    courses = load_courses()
    course_data = course.model_dump()
    courses.append(course_data)
    save_courses(courses)

    return {
        "msg": "course added successfully",
        "course": course_data,
        "total": len(courses),
    }
