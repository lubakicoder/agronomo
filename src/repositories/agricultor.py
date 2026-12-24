from src.models.model import Agricultor
from sqlalchemy.orm import Session


class RepositoryAgricultor:

    @staticmethod
    def create(nome, email, numero, senha, latitude, longitude, db: Session):
        agricultor = Agricultor(nome, email, numero, senha, latitude, longitude)
        db.add(agricultor)
        db.commit()
        db.refresh(agricultor)

    @staticmethod
    def query_by_id(id, db: Session):
        return db.query(Agricultor).filter(Agricultor.id == id).first()

    @staticmethod
    def query_by_email(email, db: Session):
        return db.query(Agricultor).filter(Agricultor.email == email).first()
