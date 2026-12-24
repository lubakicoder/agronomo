from fastapi import FastAPI
from src.routers import router_prever, auth, agricultor
from src.config.segurity import limiter
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

app=FastAPI(title='AgroSafe', version='1.0', description='sistema criado para resolver um problema relacionando' \
'agricultura e seguros ajudando ambos, por efeito de analisar varias fontes meteorologica dando probabilidade e risco com recomandações')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_headers=['*'],
    allow_methods=['*']
)
app.add_middleware(SlowAPIMiddleware)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


app.include_router(router_prever.router)
app.include_router(auth.router)
app.include_router(agricultor.router)
app.mount('/', StaticFiles(directory='static', html=True), name='static')