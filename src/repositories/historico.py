from sqlalchemy.orm import Session
from src.models.model import Historico


class RepositoryHistorico:

    @staticmethod
    def create(mensagem, db: Session):
        historico = Historico(mensagem)
        db.add(historico)
        db.commit()
        db.refresh(historico)

    @staticmethod
    def query(db: Session):
        return db.query(Historico).all()

    @classmethod
    def query_id(cls, id, db: Session):
        return db.query(Historico).filter(Historico.id == id).first()

    @classmethod
    def drop(cls, id, db: Session):
        historico = cls.query_id(id, db)
        db.delete(historico)
        db.commit()