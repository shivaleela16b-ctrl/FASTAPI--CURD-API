from datetime import date

from pydantic import BaseModel, EmailStr, Field


class EmployeeBase(BaseModel):
    name: str = Field(min_length=1, max_length=100, examples=["Jane Doe"])
    email: EmailStr = Field(examples=["jane.doe@example.com"])
    department: str = Field(min_length=1, max_length=100, examples=["Engineering"])
    position: str = Field(min_length=1, max_length=100, examples=["Software Engineer"])
    salary: float = Field(gt=0, examples=[75000.0])
    hire_date: date | None = Field(default=None, examples=["2026-01-15"])


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    department: str | None = Field(default=None, min_length=1, max_length=100)
    position: str | None = Field(default=None, min_length=1, max_length=100)
    salary: float | None = Field(default=None, gt=0)
    hire_date: date | None = None


class Employee(EmployeeBase):
    id: int
