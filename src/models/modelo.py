import pandas as pd, joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import MinMaxScaler


df = pd.read_csv('meteorologia_treino.csv')
df = df.dropna(axis=0)
X = df.drop('risco', axis=1)
y = df['risco']

normalize=MinMaxScaler()
X = normalize.fit_transform(X)
X_train, X_test, y_train, y_test = train_test_split(X, y, train_size=2/3, random_state=42)
modelo = RandomForestClassifier()
modelo.fit(X_train, y_train)
joblib.dump(modelo, 'previsao_risco.joblib')
joblib.dump(normalize, 'normalize.joblib')
