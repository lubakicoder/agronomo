from fastapi import status, APIRouter, HTTPException, Request, Response, Depends
from sqlalchemy.orm import Session
from src.services.agricultor import ServiceAgricultor
from src.schemas.schemas import SchemaAgricultorLogin
from src.config.deps import connect
from src.config.segurity import create_access_token, create_refresh_token, validar_token, limiter
from src.services.service_erro import ServiceError

router = APIRouter(prefix='/auth', tags=['AUTHENTICATION'])

@router.post('/login')
@limiter.limit('5/minute')
async def login(request: Request, response: Response, a: SchemaAgricultorLogin, db: Session = Depends(connect)):
    try:
        ServiceAgricultor.login(a, db)
        agricultor = ServiceAgricultor.identify_email(a.email, db)
        access_token = create_access_token(agricultor.id)
        refresh_token = create_refresh_token(agricultor.id)
        
        response.set_cookie(key='access_token', value=access_token, max_age=15*60, path='/', secure=False, httponly=True, samesite='lax')
        response.set_cookie(key='refresh_token', value=refresh_token, max_age=7*24*3600, path='/', secure=False, httponly=True, samesite='lax')
        return {"mensagem": "Login efetuado com sucesso"}
    except ServiceError as e:
        raise HTTPException(status_code=e.status_code, detail=e.msg)


@router.post('/refresh')
async def refresh(request: Request, response: Response):
    token = request.cookies.get('refresh_token')
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Sessão expirada')
    payload = validar_token(token)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Token inválido')
    new_access_token = create_access_token(int(payload.get('sub')))
    response.set_cookie(key='access_token', value=new_access_token, max_age=15*60, path='/', secure=False, httponly=True, samesite='lax')
    return {"mensagem": "Sessão renovada"}


@router.post('/logout')
async def logout(response: Response):
    response.delete_cookie('access_token', path='/', secure=False, httponly=True, samesite='lax')
    response.delete_cookie('refresh_token', path='/', secure=False, httponly=True, samesite='lax')
    return {"mensagem": "Sessão encerrada"}
