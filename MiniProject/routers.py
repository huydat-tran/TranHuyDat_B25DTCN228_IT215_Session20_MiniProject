from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db
from models import Student, Classroom
from schemas import StudentCreate, StudentUpdate, StudentResponse
from responses import build_response

router = APIRouter(prefix="/students", tags=["Students"])


@router.get("")
def get_students(
    request: Request,
    search: Optional[str] = None,
    class_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Student)

    if search:
        query = query.filter(
            (Student.full_name.ilike(f"%{search}%"))
            | (Student.student_code.ilike(f"%{search}%"))
            | (Student.email.ilike(f"%{search}%"))
        )
    if class_id:
        query = query.filter(Student.class_id == class_id)

    students = query.all()
    data = [StudentResponse.model_validate(s).model_dump() for s in students]

    return build_response(
        status_code=status.HTTP_200_OK,
        message="Lấy danh sách sinh viên thành công"
        if students
        else "Không có dữ liệu",
        request=request,
        data=data,
    )


@router.get("/{student_id}")
def get_student(student_id: int, request: Request, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Không tìm thấy sinh viên")

    data = StudentResponse.model_validate(student).model_dump()
    return build_response(
        status_code=status.HTTP_200_OK,
        message="Lấy thông tin sinh viên thành công",
        request=request,
        data=data,
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_student(
    student_in: StudentCreate, request: Request, db: Session = Depends(get_db)
):
    classroom = db.query(Classroom).filter(Classroom.id == student_in.class_id).first()
    if not classroom:
        raise HTTPException(status_code=400, detail="Lớp học không tồn tại")
    if classroom.status != "active":
        raise HTTPException(status_code=400, detail="Lớp học đang không hoạt động")

    current_students_count = (
        db.query(Student).filter(Student.class_id == classroom.id).count()
    )
    if current_students_count >= classroom.max_students:
        raise HTTPException(status_code=400, detail="Lớp học đã đủ số lượng sinh viên")

    if (
        db.query(Student)
        .filter(Student.student_code == student_in.student_code)
        .first()
    ):
        raise HTTPException(status_code=400, detail="Mã sinh viên đã tồn tại")
    if db.query(Student).filter(Student.email == student_in.email).first():
        raise HTTPException(status_code=400, detail="Email đã tồn tại")

    new_student = Student(**student_in.model_dump())
    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    data = StudentResponse.model_validate(new_student).model_dump()
    return build_response(
        status_code=status.HTTP_201_CREATED,
        message="Thêm mới sinh viên thành công",
        request=request,
        data=data,
    )


@router.put("/{student_id}")
def update_student(
    student_id: int,
    student_in: StudentUpdate,
    request: Request,
    db: Session = Depends(get_db),
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Không tìm thấy sinh viên")

    if (
        db.query(Student)
        .filter(
            Student.student_code == student_in.student_code, Student.id != student_id
        )
        .first()
    ):
        raise HTTPException(
            status_code=400, detail="Mã sinh viên đã tồn tại ở hồ sơ khác"
        )
    if (
        db.query(Student)
        .filter(Student.email == student_in.email, Student.id != student_id)
        .first()
    ):
        raise HTTPException(status_code=400, detail="Email đã tồn tại ở hồ sơ khác")

    if student.class_id != student_in.class_id:
        classroom = (
            db.query(Classroom).filter(Classroom.id == student_in.class_id).first()
        )
        if not classroom:
            raise HTTPException(status_code=400, detail="Lớp học mới không tồn tại")
        if classroom.status != "active":
            raise HTTPException(
                status_code=400, detail="Lớp học mới đang không hoạt động"
            )

        current_students_count = (
            db.query(Student).filter(Student.class_id == classroom.id).count()
        )
        if current_students_count >= classroom.max_students:
            raise HTTPException(
                status_code=400, detail="Lớp học mới đã đủ số lượng sinh viên"
            )

    for key, value in student_in.model_dump().items():
        setattr(student, key, value)

    db.commit()
    db.refresh(student)

    data = StudentResponse.model_validate(student).model_dump()
    return build_response(
        status_code=status.HTTP_200_OK,
        message="Cập nhật thông tin sinh viên thành công",
        request=request,
        data=data,
    )
