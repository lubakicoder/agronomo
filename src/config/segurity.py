import bcrypt
from jose import  jwt, JWTError
from datetime import datetime, timezone, timedelta
from src.config import Config
from slowapi import Limiter
from slowapi.util import get_remote_address


KEY = Config.KEY
ALGORITHM = Config.ALGORITHM

def password_hash(password):
    hash = password.encode('utf-8')[:72]
    salt = bcrypt.gensalt(rounds=12)
    criptografy = bcrypt.hashpw(hash, salt)
    return criptografy.decode('utf-8')

def password_verify(password, password_hash):
    try:
        return bcrypt.checkpw(password.encode('utf-8')[:72], password_hash.encode('utf-8'))
    except Exception as e:
        raise print(e)

def create_access_token(id):
    exp = datetime.now(timezone.utc) + timedelta(minutes=15)
    playload = {'sub': str(id),'type': 'access', 'exp': exp}
    token = jwt.encode(playload, KEY, algorithm=ALGORITHM)
    return token

def create_refresh_token(id):
    exp = datetime.now(timezone.utc) + timedelta(days=7)
    playload = {'sub': str(id),'type': 'refresh', 'exp': exp}
    token = jwt.encode(playload, KEY, algorithm=ALGORITHM)
    return token

def validar_token(token):
    try:
        return jwt.decode(token, KEY, algorithms=[ALGORITHM])
    except JWTError:
        return None

limiter = Limiter(key_func=get_remote_address, default_limits=['100/minute'])