from pydantic import BaseModel, EmailStr, Field


class SchemaAgricultorCreate(BaseModel):
    nome: str = Field(..., max_length=30)
    email: EmailStr = Field(..., min_length=10, max_length=50)
    numero: str = Field(..., min_length=9, max_length=9)
    senha: str = Field(..., min_length=6, max_length=24)
    latitude: float = Field(...)
    longitude: float = Field(...)

    class Config:
        from_attributes = True

class SchemaAgriculorLogin(BaseModel):
    email: EmailStr
    senha: str

    class Config:
        from_attributes = True

class SchemaAgricultor(BaseModel):
    nome: str
    email: str
    numero: str

    class Config:
        from_attributes = True