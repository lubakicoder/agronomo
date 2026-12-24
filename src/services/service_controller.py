from src.services.service_api import obter_clima_consolidado
from src.services.service_previsao import prever
from src.services.service_recomendacao import recomendar

class Controller:

    @staticmethod
    async def analisar_risco_e_recomendar(lat: float, lon: float, cultura: str, fase: str) -> dict:
        dados_clima = await obter_clima_consolidado(lat, lon)
        atual = dados_clima["atual"]
        proximos_dias = dados_clima["proximos_dias"]

        # Ordem exata: [chuva, temperatura, humidade]
        features_modelo = [
            atual["chuva"],
            atual["temperatura"],
            atual["humidade"]
        ]

        probabilidade = prever(features_modelo)

        chuva_total_5d = sum(d["chuva_mm"] for d in proximos_dias)
        if chuva_total_5d > 50 or atual["chuva"] > 20:
            tipo_risco = "Excesso de chuva / Inundação"
        elif chuva_total_5d < 2 and atual["temperatura"] > 32:
            tipo_risco = "Seca / Stress térmico"
        else:
            tipo_risco = "Condições moderadas"

        risco_estruturado = {
            "tipo": tipo_risco,
            "probabilidade": round(probabilidade, 2),
            "proximos_dias": proximos_dias
        }

        conselho_agronomo = await recomendar(
            cultura=cultura,
            fase=fase,
            clima=atual,
            risco=risco_estruturado
        )

        return {
            "clima": dados_clima,
            "risco": risco_estruturado,
            "recomendacao": conselho_agronomo
        }
