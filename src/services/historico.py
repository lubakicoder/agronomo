from sqlalchemy.orm import Session
from src.models.model import Historico

class ServiceHistorico:

    @staticmethod
    def create_historico(
        db: Session,
        agricultor_id: int,
        cultura: str,
        fase: str,
        clima: dict,
        risco: dict,
        recomendacao: str
    ):
        novo_registo = Historico(
            agricultor_id=agricultor_id,
            cultura=cultura,
            fase=fase,
            temperatura=clima["temperatura"],
            chuva=clima["chuva"],
            humidade=clima["humidade"],
            tipo_risco=risco["tipo"],
            probabilidade_risco=risco["probabilidade"],
            recomendacao=recomendacao
        )
        db.add(novo_registo)
        db.commit()
        db.refresh(novo_registo)
        return novo_registo

    @staticmethod
    def query_by_agricultor(agricultor_id: int, db: Session):
        return (
            db.query(Historico)
            .filter(Historico.agricultor_id == agricultor_id)
            .order_by(Historico.data_consulta.desc())
            .all()
        )
