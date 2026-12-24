import asyncio
import httpx
from fastapi import HTTPException
from src.config import Config

async def fetch_open_meteo(client: httpx.AsyncClient, lat: float, lon: float) -> dict | None:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "daily": "temperature_2m_max,precipitation_sum",
        "forecast_days": 5,
        "timezone": "Africa/Luanda"
    }
    try:
        res = await client.get(url, params=params, timeout=10.0)
        res.raise_for_status()
        data = res.json()
        current = data["current"]
        daily = data["daily"]
        
        return {
            "temperatura": current["temperature_2m"],
            "humidade": current["relative_humidity_2m"],
            "chuva_atual": current["precipitation"],
            "vento": current["wind_speed_10m"],
            "previsao_5_dias": [
                {"data": daily["time"][i], "temp_max": daily["temperature_2m_max"][i], "chuva_mm": daily["precipitation_sum"][i]}
                for i in range(len(daily["time"]))
            ]
        }
    except Exception:
        return None


async def fetch_weather_api(client: httpx.AsyncClient, lat: float, lon: float) -> dict | None:
    url = "https://api.weatherapi.com/v1/forecast.json"
    params = {
        "key": Config.WEATHER_API_KEY,
        "q": f"{lat},{lon}",
        "days": 5,
        "aqi": "no"
    }
    try:
        res = await client.get(url, params=params, timeout=10.0)
        res.raise_for_status()
        data = res.json()
        current = data["current"]
        forecast = data["forecast"]["forecastday"]
        
        return {
            "temperatura": current["temp_c"],
            "humidade": current["humidity"],
            "chuva_atual": current["precip_mm"],
            "vento": current["wind_kph"],
            "previsao_5_dias": [
                {"data": day["date"], "temp_max": day["day"]["maxtemp_c"], "chuva_mm": day["day"]["totalprecip_mm"]}
                for day in forecast
            ]
        }
    except Exception:
        return None


async def obter_clima_consolidado(lat: float, lon: float) -> dict:
    async with httpx.AsyncClient(headers={"User-Agent": "AgroSafe/1.0"}) as client:
        meteo, wapi = await asyncio.gather(
            fetch_open_meteo(client, lat, lon),
            fetch_weather_api(client, lat, lon)
        )

    fontes_ativas = [f for f in (meteo, wapi) if f is not None]

    if not fontes_ativas:
        raise HTTPException(status_code=503, detail="Todas as fontes meteorológicas estão indisponíveis.")

    temp_media = round(sum(f["temperatura"] for f in fontes_ativas) / len(fontes_ativas), 1)
    humidade_media = round(sum(f["humidade"] for f in fontes_ativas) / len(fontes_ativas), 1)
    chuva_media = round(sum(f["chuva_atual"] for f in fontes_ativas) / len(fontes_ativas), 1)
    vento_media = round(sum(f["vento"] for f in fontes_ativas) / len(fontes_ativas), 1)

    previsao = meteo["previsao_5_dias"] if meteo else wapi["previsao_5_dias"]

    return {
        "fontes_utilizadas": len(fontes_ativas),
        "atual": {
            "temperatura": temp_media,
            "humidade": humidade_media,
            "chuva": chuva_media,
            "vento": vento_media
        },
        "proximos_dias": previsao
    }
