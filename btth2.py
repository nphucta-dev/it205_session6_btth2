from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18},
]


class StudentCreate(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    age: int = Field(gt=0)


class StudentUpdate(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    age: int = Field(gt=0)


def find_student(student_id: int):
    for s in students:
        if s["id"] == student_id:
            return s
    return None


def next_id():
    return max((s["id"] for s in students), default=0) + 1


@app.post("/students", status_code=201)
def create_student(payload: StudentCreate):
    if any(s["code"].lower() == payload.code.lower() for s in students):
        raise HTTPException(status_code=400, detail="Student code already exists")

    new_student = {"id": next_id(), **payload.model_dump()}
    students.append(new_student)
    return new_student


@app.get("/students")
def get_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None,
):
    result = students

    if keyword:
        kw = keyword.lower()
        result = [
            s for s in result
            if kw in s["name"].lower() or kw in s["code"].lower() or kw in s["email"].lower()
        ]

    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]

    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return result


@app.get("/students/{student_id}")
def get_student(student_id: int):
    student = find_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@app.put("/students/{student_id}")
def update_student(student_id: int, payload: StudentUpdate):
    student = find_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    if any(s["code"].lower() == payload.code.lower() and s["id"] != student_id for s in students):
        raise HTTPException(status_code=400, detail="Student code already exists")

    student.update(payload.model_dump())
    return student


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    student = find_student(student_id)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    students.remove(student)
    return {"message": f"Student {student_id} deleted"}