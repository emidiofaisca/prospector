# ============================================================
#  sender/email_sender.py — Envío por Gmail SMTP
# ============================================================

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import GMAIL_USER, GMAIL_PASSWORD, TU_NOMBRE


def enviar_email(destinatario: str, asunto: str, cuerpo: str) -> dict:
    """
    Envía un email por Gmail SMTP.
    
    Returns:
        {"ok": bool, "error": str}
    """
    if not destinatario or "@" not in destinatario:
        return {"ok": False, "error": "Email destinatario inválido"}

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = asunto
        msg["From"]    = f"{TU_NOMBRE} <{GMAIL_USER}>"
        msg["To"]      = destinatario

        # Solo texto plano — más natural, menos spam
        parte_texto = MIMEText(cuerpo, "plain", "utf-8")
        msg.attach(parte_texto)

        contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        contexto.check_hostname = False
        contexto.verify_mode = ssl.CERT_NONE
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=contexto) as server:
            server.login(GMAIL_USER, GMAIL_PASSWORD)
            server.sendmail(GMAIL_USER, destinatario, msg.as_string())

        return {"ok": True, "error": ""}

    except smtplib.SMTPAuthenticationError:
        return {
            "ok": False,
            "error": "Credenciales Gmail incorrectas. Revisa GMAIL_USER y GMAIL_PASSWORD en config.py. Asegúrate de usar una Contraseña de Aplicación, no tu contraseña normal."
        }
    except smtplib.SMTPRecipientsRefused:
        return {"ok": False, "error": f"Email rechazado por el servidor: {destinatario}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def get_mejor_email(negocio: dict) -> str:
    """Devuelve el mejor email disponible para el negocio."""
    # Prioridad: Email_PW (extraído de la web) > Email > Email_RRSS
    for campo in ["Email_PW", "Email", "Email_RRSS"]:
        val = negocio.get(campo, "").strip()
        if val and "@" in val and val.lower() not in ["no", ""]:
            return val
    return ""
