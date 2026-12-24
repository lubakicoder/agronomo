from datetime import datetime
from typing import Literal
from pydantic import BaseModel, EmailStr, Field, field_validator
import re

class SchemaAgricultorCreate(BaseModel):
    nome: str = Field(..., min_length=3, max_length=120)
    email: EmailStr
    numero: str
    senha: str = Field(..., min_length=6)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)

    @field_validator("numero")
    @classmethod
    def validar_telefone_angola(cls, v: str) -> str:
        limpo = re.sub(r"[\s\-]", "", v)
        if re.match(r"^9\d{8}$", limpo):
            return f"+244{limpo}"
        if not re.match(r"^\+2449\d{8}$", limpo):
            raise ValueError("Número inválido. Use o formato +2449XXXXXXXX ou 9XXXXXXXX.")
        return limpo


class SchemaAgricultorLogin(BaseModel):
    email: EmailStr
    senha: str
    
    class Config:
        from_attributes = True



class SchemaAgricultor(BaseModel):
    id: int
    nome: str
    email: EmailStr
    numero: str
    latitude: float
    longitude: float
    criado_em: datetime

    class Config:
        from_attributes = True


class SchemaData(BaseModel):
    cultura: Literal["milho", "feijão", "mandioca"]
    fase: Literal["plantio", "crescimento", "colheita"]


class SchemaHistoricoResponse(BaseModel):
    id: int
    cultura: str
    fase: str
    temperatura: float
    chuva: float
    humidade: float
    tipo_risco: str
    probabilidade_risco: float
    recomendacao: str
    data_consulta: datetime

    class Config:
        from_attributes = True
