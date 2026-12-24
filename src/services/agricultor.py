from src.repositories.agricultor import RepositoryAgricultor
from src.schemas.schemas import SchemaAgricultorCreate, SchemaAgricultorLogin
from src.config.segurity import (password_hash, password_verify)
from .service_erro import ServiceError
from sqlalchemy.orm import Session
from fastapi import status


class ServiceAgricultor:

    @staticmethod
    def identify_email(email, db: Session):
        agricultor = RepositoryAgricultor.query_by_email(email, db)
        if not agricultor:
            raise ServiceError('Agricultor não encontrado', status.HTTP_404_NOT_FOUND)
        return agricultor

    @classmethod
    def verify_email(cls, email, db: Session):
        agricultor = RepositoryAgricultor.query_by_email(email, db)
        if not agricultor:
            return False
        return agricultor

    @classmethod
    def create_agricultor(cls, a: SchemaAgricultorCreate, db: Session):
        agricultor = cls.verify_email(a.email, db)
        if agricultor:
            raise ServiceError('Agricultor existente')
        hash_senha = password_hash(a.senha)
        RepositoryAgricultor.create(a.nome, a.email, a.numero, hash_senha, a.latitude, a.longitude, db)

    @classmethod
    def login(cls, a: SchemaAgricultorLogin, db: Session):
        agricultor = cls.verify_email(a.email, db)
        if not agricultor:
            raise ServiceError('Email não encontrado', status.HTTP_404_NOT_FOUND)
        senha = password_verify(a.senha, agricultor.senha)
        if not senha:
            raise ServiceError('Senha incorreta')
        return True

    @staticmethod
    def identify_id(id: int, db: Session):
        agricultor = RepositoryAgricultor.query_by_id(id, db)
        if not agricultor:
            raise ServiceError('Agricultor não encontrado', status.HTTP_404_NOT_FOUND)
        return agricultor