from pydantic import BaseModel, EmailStr, Field


class AgentCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=200)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    department: str = Field(min_length=2, max_length=150)


class DepartmentUpdate(BaseModel):
    department: str = Field(min_length=2, max_length=150)
