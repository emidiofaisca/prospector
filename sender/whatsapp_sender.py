# ============================================================
#  sender/whatsapp_sender.py — Envío por WhatsApp
#  Opción A: Twilio (recomendado, sin riesgo de baneo)
#  Opción B: CallMeBot (gratis, para pruebas)
# ============================================================

import requests
import urllib.parse
from config import (
    TWILIO_SID, TWILIO_TOKEN, TWILIO_FROM,
    CALLMEBOT_PHONE, CALLMEBOT_APIKEY,
)


def enviar_whatsapp(numero: str, mensaje: str) -> dict:
    """
    Envía WhatsApp al número dado.
    Usa Twilio si está configurado, si no intenta CallMeBot.
    
    El número debe estar en formato internacional: +34612345678
    Returns:
        {"ok": bool, "error": str, "metodo": str}
    """
    numero = _limpiar_numero(numero)
    if not numero:
        return {"ok": False, "error": "Número inválido", "metodo": "ninguno"}

    # Intentar Twilio primero
    if TWILIO_SID and TWILIO_TOKEN:
        return _enviar_twilio(numero, mensaje)

    # Fallback a CallMeBot
    if CALLMEBOT_PHONE and CALLMEBOT_APIKEY:
        return _enviar_callmebot(numero, mensaje)

    return {
        "ok": False,
        "error": "No hay credenciales de WhatsApp configuradas en config.py",
        "metodo": "ninguno",
    }


def _enviar_twilio(numero: str, mensaje: str) -> dict:
    """Envía via Twilio WhatsApp API."""
    try:
        from twilio.rest import Client
        client = Client(TWILIO_SID, TWILIO_TOKEN)
        message = client.messages.create(
            body=mensaje,
            from_=TWILIO_FROM,
            to=f"whatsapp:{numero}",
        )
        return {"ok": True, "error": "", "metodo": "twilio", "sid": message.sid}
    except ImportError:
        return {
            "ok": False,
            "error": "Twilio no instalado. Ejecuta: pip install twilio",
            "metodo": "twilio",
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "metodo": "twilio"}


def _enviar_callmebot(numero: str, mensaje: str) -> dict:
    """Envía via CallMeBot (solo para pruebas, 1 número)."""
    try:
        mensaje_enc = urllib.parse.quote(mensaje)
        url = (
            f"https://api.callmebot.com/whatsapp.php"
            f"?phone={CALLMEBOT_PHONE}&text={mensaje_enc}&apikey={CALLMEBOT_APIKEY}"
        )
        r = requests.get(url, timeout=15)
        if r.status_code == 200 and "Message queued" in r.text:
            return {"ok": True, "error": "", "metodo": "callmebot"}
        return {
            "ok": False,
            "error": f"CallMeBot respondió: {r.text[:100]}",
            "metodo": "callmebot",
        }
    except Exception as e:
        return {"ok": False, "error": str(e), "metodo": "callmebot"}


def _limpiar_numero(numero: str) -> str:
    """Normaliza el número a formato internacional +34XXXXXXXXX."""
    if not numero:
        return ""
    # Quitar todo excepto dígitos y +
    limpio = "".join(c for c in numero if c.isdigit() or c == "+")
    # Si empieza por 6, 7, 8, 9 → asumir España
    if limpio and limpio[0] in "6789" and len(limpio) == 9:
        limpio = "+34" + limpio
    elif limpio and not limpio.startswith("+"):
        limpio = "+" + limpio
    # Validar longitud mínima
    if len(limpio) < 10:
        return ""
    return limpio


def get_mejor_whatsapp(negocio: dict) -> str:
    """Devuelve el mejor número de WhatsApp/teléfono del negocio."""
    for campo in ["WhatsApp_PW", "WhatsApp_en_web", "WhatsApp_RRSS", "Telefono"]:
        val = negocio.get(campo, "").strip()
        if val and val.lower() not in ["no", "", "nan"]:
            limpio = _limpiar_numero(val)
            if limpio:
                return limpio
    return ""
