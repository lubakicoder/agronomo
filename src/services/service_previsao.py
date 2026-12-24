import joblib
import numpy as np

MODELO_RISCO = joblib.load('previsao_risco.joblib')
NORMALIZER = joblib.load('normalize.joblib')

def prever(features: list) -> float:
    # Converte [chuva, temperatura, humidade] para formato 2D [[chuva, temperatura, humidade]]
    X = np.array([features], dtype=float)
    X_norm = NORMALIZER.transform(X)
    
    # predict_proba devolve [[prob_sem_risco, prob_com_risco]]
    probabilidade = MODELO_RISCO.predict_proba(X_norm)[0][1]
    return float(probabilidade)
