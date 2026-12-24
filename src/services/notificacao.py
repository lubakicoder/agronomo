import smtplib
import asyncio
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from src.config import Config

logger = logging.getLogger(__name__)

def _enviar_smtp_sincrono(email_destino: str, assunto: str, corpo_texto: str) -> bool:
    msg = MIMEMultipart()
    msg["From"] = f"AgroSafe Angola <{Config.EMAIL_REMETENTE}>"
    msg["To"] = email_destino
    msg["Subject"] = assunto

    msg.attach(MIMEText(corpo_texto, "plain", "utf-8"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
            server.login(Config.EMAIL_REMETENTE, Config.EMAIL_SENHA_APP)
            server.send_message(msg)
        logger.info(f"Email de alerta enviado para {email_destino}")
        return True
    except Exception as e:
        logger.error(f"Erro ao enviar email: {str(e)}")
        return False


async def enviar_alerta_agricultor(email_destino: str, mensagem: str, cultura: str = "") -> bool:
    assunto = f"ALERTA VERMELHO AgroSafe — Proteção da lavoura ({cultura.upper()})"
    return await asyncio.to_thread(_enviar_smtp_sincrono, email_destino, assunto, mensagem)
