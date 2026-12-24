from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .db import Base

class Agricultor(Base):
    __tablename__ = "agricultores"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(120), nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    numero = Column(String(30), nullable=False)
    senha = Column(String(255), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    criado_em = Column(DateTime, default=datetime.utcnow)

    historicos = relationship("Historico", back_populates="agricultor", cascade="all, delete-orphan")

    def __init__(self, nome, email, numero, senha, latitude, longitude):
        self.nome = nome
        self.email = email
        self.numero = numero
        self.senha = senha
        self.latitude = latitude
        self.longitude = longitude

class Historico(Base):
    __tablename__ = "historicos"

    id = Column(Integer, primary_key=True, index=True)
    agricultor_id = Column(Integer, ForeignKey("agricultores.id"), nullable=False)
    
    cultura = Column(String(50), nullable=False)
    fase = Column(String(50), nullable=False)
    
    temperatura = Column(Float, nullable=False)
    chuva = Column(Float, nullable=False)
    humidade = Column(Float, nullable=False)
    
    tipo_risco = Column(String(100), nullable=False)
    probabilidade_risco = Column(Float, nullable=False)
    recomendacao = Column(Text, nullable=False)
    
    data_consulta = Column(DateTime, default=datetime.utcnow)

    agricultor = relationship("Agricultor", back_populates="historicos")

    def __init__(self, agricultor_id, cultura, fase, temperatura, chuva, humidade, tipo_risco, probabilidade_risco, recomendacao):
        self.agricultor_id = agricultor_id
        self.cultura = cultura
        self.fase = fase
        self.temperatura = temperatura
        self.chuva = chuva
        self.humidade = humidade
        self.tipo_risco = tipo_risco
        self.probabilidade_risco = probabilidade_risco
        self.recomendacao = recomendacao