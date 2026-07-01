from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr


app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A",
        "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B",
        "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class Student(BaseModel):
    name: str
    email: EmailStr
    age: int


@app.post("/students", status_code=status.HTTP_201_CREATED)
def post_student(code: str, student: Student):
    code_existing = any([s["code"] == code for s in students])
    if code_existing:
        raise HTTPException(
            status_code=409, detail="Mã sinh viên này đã có trong hệ thống")
    new_id = max([s["id"] for s in students], default=0) + 1
    new_student = {"id": new_id, "code": code, **student.model_dump()}
    students.append(new_student)
    return {
        "message": "Thêm sinh viên thành công",
        "data": new_student
    }


@app.get("/students")
def get_student(
    keyword: str = None,
    min_age: int = None,
    max_age: int = None
):
    filtered_student = students
    if keyword:
        filtered_student = [
            s for s in students if keyword.lower() in s["name"]
            or keyword.lower() in s["code"]
            or keyword.lower() in s["email"]
        ]
    if min_age:
        filtered_student = [
            s for s in students if keyword.lower() in s["age"] >= min_age
        ]

    if max_age:
        filtered_student = [
            s for s in students if keyword.lower() in s["age"] <= max_age
        ]

    return {
        "message": "Danh sách tìm kiếm Sinh viên" if keyword or min_age or max_age else "Danh sách Sinh viên",
        "data": filtered_student
    }


@app.get("/students/{student_id}")
def get_student_detail(student_id: int):
    student_detail = [s for s in students if s["id"] == student_id]
    if not student_detail:
        raise HTTPException(status_code=404, detail="Student not found.")
    return {
        "message": f"Thông tin chi tiết của sinh viên có id là {student_id}"
    }


@app.put("/students/{student_id}")
def put_student(student_id: int, student: Student):
    curr_student = None
    for s in students:
        if s["id"] == student_id:
            curr_student = s
            break
    if not curr_student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sinh viên không tồn tại"
        )
    curr_student.update({**student.model_dump()})
    return {
        "message": "Cập nhật khóa học thành công",
        "data": curr_student
    }


@app.delete("/students/{student_id}")
def del_student(student_id: int):
    for index, s in enumerate(students):
        if s["id"] == student_id:
            students.pop(index)
            return {
                "message": "Đã xóa thành công khóa học",
                "data": s
            }
