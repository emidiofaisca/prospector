# ============================================================
#  message_generator.py — Genera mensajes humanos con Claude API
# ============================================================

import anthropic
import httpx
import json
import re
from config import ANTHROPIC_KEY, TU_NOMBRE, TU_WHATSAPP, TU_EMAIL, TU_WEB
from classifier import get_context

client = anthropic.Anthropic(
    api_key=ANTHROPIC_KEY,
    http_client=httpx.Client(verify=False),
)


def _build_prompt(negocio: dict, canal: str) -> str:
    """Construye el prompt con toda la info del negocio."""
    rubro   = negocio.get("Tipo", "negocio")
    nombre  = negocio.get("Nombre", "")
    zona    = negocio.get("Zona", "Madrid")
    rating  = negocio.get("Rating", "")
    nval    = negocio.get("Num_Valoraciones", "")
    ig      = negocio.get("Instagram", "")
    fb      = negocio.get("Facebook", "")

    ctx = get_context(rubro)

    # Info de redes sociales disponible
    rrss_info = ""
    if ig and ig not in ["No", ""]:
        rrss_info += f"- Instagram: {ig}\n"
    if fb and fb not in ["No", ""]:
        rrss_info += f"- Facebook: {fb}\n"

    valoraciones_info = ""
    if rating and nval:
        valoraciones_info = f"Tiene {nval} valoraciones en Google con una nota de {rating}/5."

    longitud = "entre 4 y 6 líneas cortas" if canal == "whatsapp" else "entre 6 y 10 líneas"
    formato  = "sin formato markdown, sin asteriscos, sin emojis" if canal == "whatsapp" else "sin formato markdown, sin asteriscos, puedes usar algún emoji si encaja con el tono"

    prompt = f"""Eres {TU_NOMBRE}, un freelancer especializado en automatización con Python e inteligencia artificial.
Estás escribiendo un mensaje de prospección a mano, de forma personal, para un negocio concreto.

NEGOCIO AL QUE ESCRIBES:
- Nombre: {nombre}
- Tipo: {rubro}
- Zona: {zona}
- {valoraciones_info}
{rrss_info}

CONTEXTO DEL SECTOR:
Problema frecuente en este rubro: {ctx['problema']}
Lo que puedes ofrecerles: {ctx['lo_que_hago']}

CANAL: {canal.upper()}
Longitud ideal: {longitud}
Formato: {formato}

INSTRUCCIONES CRÍTICAS:
1. El mensaje tiene que sonar como si una persona real lo hubiera escrito después de mirar un momento su negocio. No como un mail de marketing masivo.
2. Menciona el nombre del negocio de forma natural, no en el primer párrafo.
3. Toca el problema del sector de forma específica, no genérica. Que sienta que entiendes su día a día.
4. No menciones Python, scripts, código, ni nada técnico. Habla en resultados y beneficios concretos.
5. No seas demasiado vendedor. El tono es {ctx['tono']}.
6. Al final del mensaje, en las últimas 2 líneas, incluye de forma natural:
   - Una frase corta invitando a ver tu web ({TU_WEB}) como si fuera algo secundario, no como un CTA agresivo. Ejemplo: "Si quieres echarle un vistazo a lo que hago: {TU_WEB}"
   - Tu nombre ({TU_NOMBRE}) y {f'tu WhatsApp ({TU_WHATSAPP})' if canal == 'whatsapp' else f'tu email ({TU_EMAIL})'}.
7. NO incluyas asunto. Solo el cuerpo del mensaje.
8. Habla de tú, no de usted, a menos que el rubro sea muy formal (gestoría, clínica).

Escribe SOLO el mensaje, sin introducción, sin comillas, sin explicación de lo que vas a hacer."""

    return prompt


def generar_mensaje(negocio: dict, canal: str = "email") -> dict:
    """
    Genera un mensaje personalizado para el negocio.
    
    Returns:
        {
          "asunto": str,       # solo para email
          "cuerpo": str,
          "canal": str,
          "ok": bool
        }
    """
    canal = canal.lower()
    if canal not in ["email", "whatsapp"]:
        canal = "email"

    try:
        prompt = _build_prompt(negocio, canal)

        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}]
        )

        cuerpo = response.content[0].text.strip()

        # Generar asunto si es email
        asunto = ""
        if canal == "email":
            asunto = _generar_asunto(negocio)

        return {
            "asunto": asunto,
            "cuerpo": cuerpo,
            "canal": canal,
            "ok": True,
        }

    except Exception as e:
        return {
            "asunto": "",
            "cuerpo": "",
            "canal": canal,
            "ok": False,
            "error": str(e),
        }


def _generar_asunto(negocio: dict) -> str:
    """Genera un asunto de email natural, no de marketing."""
    rubro  = negocio.get("Tipo", "negocio")
    nombre = negocio.get("Nombre", "")

    asuntos_por_rubro = {
        "peluqueria":         "Una idea para no perder reservas",
        "inmobiliaria":       "Una herramienta que puede ahorrarte tiempo con leads",
        "gestoria":           "Algo que podría ayudarte con los excels de clientes",
        "centro de estetica": "Una forma de no perder citas fuera de horario",
    }

    rubro_clean = rubro.strip().lower()
    base = asuntos_por_rubro.get(rubro_clean, "Una idea que puede interesarte")

    # Variaciones para que no sean todos iguales
    import random
    variaciones = [
        base,
        f"Hola desde Madrid — {base.lower()}",
        base,
    ]
    return random.choice(variaciones)
