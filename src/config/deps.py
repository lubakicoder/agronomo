from jose import JWTError, jwt
from src.models.db import SessionLocal
from fastapi import Request, HTTPException, status
from src.config import Config

KEY = Config.KEY
ALGORITHM = Config.ALGORITHM

def connect():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def verify_token(request: Request):
    token = request.cookies.get('access_token')
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Não autenticado')
    try:
        payload = jwt.decode(token, KEY, algorithms=[ALGORITHM])
        if payload.get('type') != 'access' or not payload.get('sub'):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Tipo de autenticação inválida')
        return payload
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Sessão expirada ou inválida')
