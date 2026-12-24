import httpx
import asyncio
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from src.services.service_controller import Controller
from src.services.agricultor import ServiceAgricultor
from src.services.historico import ServiceHistorico
from src.services.service_api import obter_clima_consolidado, fetch_open_meteo, fetch_weather_api
from src.services.service_previsao import prever
from src.services.notificacao import enviar_alerta_agricultor
from src.config.deps import verify_token, connect
from src.schemas.schemas import SchemaData, SchemaHistoricoResponse

router = APIRouter(prefix="/previsao", tags=["Previsão e Risco"])


@router.get("/weather/current")
async def get_current_weather(payload: dict = Depends(verify_token), db: Session = Depends(connect)):
    agricultor = ServiceAgricultor.identify_id(int(payload.get("sub")), db)
    dados = await obter_clima_consolidado(agricultor.latitude, agricultor.longitude)
    return {"fontes_utilizadas": dados["fontes_utilizadas"], "clima_atual": dados["atual"]}


@router.get("/weather/forecast")
async def get_weather_forecast(payload: dict = Depends(verify_token), db: Session = Depends(connect)):
    agricultor = ServiceAgricultor.identify_id(int(payload.get("sub")), db)
    dados = await obter_clima_consolidado(agricultor.latitude, agricultor.longitude)
    return {"proximos_dias": dados["proximos_dias"]}


@router.get("/weather/comparison")
async def get_weather_comparison(payload: dict = Depends(verify_token), db: Session = Depends(connect)):
    agricultor = ServiceAgricultor.identify_id(int(payload.get("sub")), db)
    async with httpx.AsyncClient() as client:
        open_meteo, weather_api = await asyncio.gather(
            fetch_open_meteo(client, agricultor.latitude, agricultor.longitude),
            fetch_weather_api(client, agricultor.latitude, agricultor.longitude)
        )
    return {"open_meteo": open_meteo, "weather_api": weather_api}


@router.post("/risk/prediction")
async def predict_risk(payload: dict = Depends(verify_token), db: Session = Depends(connect)):
    agricultor = ServiceAgricultor.identify_id(int(payload.get("sub")), db)
    dados = await obter_clima_consolidado(agricultor.latitude, agricultor.longitude)
    atual = dados["atual"]

    probabilidade = prever([atual["chuva"], atual["temperatura"], atual["humidade"]])
    return {
        "clima_atual": atual,
        "probabilidade_risco": round(probabilidade, 2),
        "alerta_vermelho": probabilidade > 0.7
    }


@router.post("/risk/recommendation")
async def get_recommendation(
    data: SchemaData,
    background_tasks: BackgroundTasks,
    payload: dict = Depends(verify_token),
    db: Session = Depends(connect)
):
    agricultor_id = int(payload.get("sub"))
    agricultor = ServiceAgricultor.identify_id(agricultor_id, db)

    resultado = await Controller.analisar_risco_e_recomendar(
        lat=agricultor.latitude,
        lon=agricultor.longitude,
        cultura=data.cultura,
        fase=data.fase
    )

    probabilidade = resultado["risco"]["probabilidade"]
    recomendacao_texto = resultado["recomendacao"]

    ServiceHistorico.create_historico(
        db=db,
        agricultor_id=agricultor_id,
        cultura=data.cultura,
        fase=data.fase,
        clima=resultado["clima"]["atual"],
        risco=resultado["risco"],
        recomendacao=recomendacao_texto
    )

    alerta_enviado = False
    if probabilidade > 0.7:
        background_tasks.add_task(
            enviar_alerta_agricultor,
            numero_destino=agricultor.numero,
            mensagem=recomendacao_texto,
            canal="whatsapp"
        )
        alerta_enviado = True

    return {**resultado, "notificacao_automatica_agendada": alerta_enviado}


@router.get("/risk/history", response_model=list[SchemaHistoricoResponse])
async def get_history(payload: dict = Depends(verify_token), db: Session = Depends(connect)):
    agricultor_id = int(payload.get("sub"))
    return ServiceHistorico.query_by_agricultor(agricultor_id, db)
