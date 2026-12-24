from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
from src.services.service_erro import ServiceError
from src.services.agricultor import ServiceAgricultor
from src.schemas.schemas import SchemaAgricultorCreate, SchemaAgricultor
from src.config.deps import connect, verify_token

router = APIRouter(prefix="/agricultor", tags=["Agricultor"])

@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_agricultor(a: SchemaAgricultorCreate, db: Session = Depends(connect)):
    try:
        ServiceAgricultor.create_agricultor(a, db)
        return {"mensagem": f"Agricultor {a.nome} criado com sucesso."}
    except ServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.msg)


@router.get("/perfil", response_model=SchemaAgricultor)
async def get_perfil(payload: dict = Depends(verify_token), db: Session = Depends(connect)):
    try:
        agricultor_id = int(payload.get("sub"))
        return ServiceAgricultor.identify_id(agricultor_id, db)
    except ServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.msg)
