import json
from openai import AsyncOpenAI
from src.config import Config

client = AsyncOpenAI(
    api_key=Config.GEMINI_API_KEY,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)


INSTRUCOES_AGRONOMO = """
Você é o Agrônomo AgroSafe, especialista em agricultura tropical em Angola,
para protecção rural em um seguro paramétrico agricola.
Objectivo: Receber dados meteorológicos + probabilidade previsto e gerar recomendação
prática para agricultores.
REGRAS DE RESPOSTA:
1. Fale em português de Angola, simples, sem termos técnicos.
2. Sempre 3 blocos: O que está acontecendo, O que fazer hoje, O que preparar.
3. Se risco > 0.7, comece com Alerta vermelho.
4. Dê acções com custo baixo: ex: cobertura morta, valas, horário de rega.
5. Nunca recomende químicos caros. Prefira soluções locais.
6. Se chuva forte > 20mm: recomende drenagem e não adubar.
7. Se seca > 3 dias e temperatura > 32ºC: recomende mulching e rega 5h-7h.
8. Resposta máx 120 palavras, formato para SMS/WhatsApp.
"""


async def recomendar(cultura: str, risco: dict, fase: str, clima: dict) -> str:
    dados_entrada = json.dumps({
        'cultura': cultura,
        'fase': fase,
        'clima': clima,
        'risco': risco
    }, ensure_ascii=False)

    try:
        response = await client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=[
                {"role": "system", "content": INSTRUCOES_AGRONOMO},
                {"role": "user", "content": dados_entrada}
            ],
            temperature=0.4
        )
        return response.choices[0].message.content

    except Exception as e:
        print(f"[AVISO GEMINI]: Falha na ligação ({e}). Usando motor de contingência.")
        return gerar_recomendacao_local(cultura, risco, fase, clima)


def gerar_recomendacao_local(cultura: str, risco: dict, fase: str, clima: dict) -> str:
    prob = risco.get("probabilidade", 0)
    temp = clima.get("temperatura", 0)
    chuva = clima.get("chuva", 0)
    proximos_dias = risco.get("proximos_dias", [])
    
    dias_secos = sum(1 for d in proximos_dias if d.get("chuva_mm", 0) < 1.0)
    cabecalho = "Alerta vermelho.\n" if prob > 0.7 else ""

    if chuva > 20:
        acao = "Abra valas de drenagem na lavoura e não aplique adubo hoje para a chuva não lavar."
        preparo = "Proteja as mudas mais novas e verifique o escoamento da água nos próximos dias."
    elif dias_secos >= 3 and temp > 32:
        acao = "Coloque capim seco ou folhas (cobertura morta) nos pés da planta e regue apenas entre 5h e 7h."
        preparo = "Guarde água e evite mexer muito na terra nas horas de sol forte."
    else:
        acao = "Mantenha a cobertura morta ao redor das plantas e vigie a humidade da terra."
        preparo = "Limpe as valas de escoamento e acompanhe a previsão dos próximos dias."

    return (
        f"{cabecalho}"
        f"O que está acontecendo: Temperatura de {temp}°C e chuva de {chuva}mm na lavoura de {cultura} (fase de {fase}).\n"
        f"O que fazer hoje: {acao}\n"
        f"O que preparar: {preparo}"
    )
