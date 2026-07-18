from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from models import GenderEnum


class StudentBase(BaseModel):
    student_code: str = Field(..., min_length=3, max_length=20)
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=16, le=60)
    gender: GenderEnum
    class_id: int = Field(..., ge=1)


class StudentCreate(StudentBase):
    pass


class StudentUpdate(StudentBase):
    pass


class ClassroomResponse(BaseModel):
    id: int
    class_code: str
    class_name: str

    class Config:
        from_attributes = True


class StudentResponse(StudentBase):
    id: int
    classroom: Optional[ClassroomResponse] = None

    class Config:
        from_attributes = True
