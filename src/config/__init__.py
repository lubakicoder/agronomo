from dotenv import load_dotenv
import os


load_dotenv()
class Config:
    KEY = os.getenv('KEY')
    DB = os.getenv('DB')
    ALGORITHM = os.getenv('ALGORITHM')
    OPENAI = os.getenv('OPENAI')
    WEATHER_API_KEY=os.getenv('WEATHER_API_KEY')
    EMAIL_REMETENTE=os.getenv('EMAIL_REMETENTE')
    EMAIL_SENHA_APP=os.getenv('EMAIL_SENHA_APP')
    GEMINI_API_KEY=os.getenv('GEMINI_API_KEY')