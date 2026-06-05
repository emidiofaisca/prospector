# ============================================================
#  classifier.py — Detecta franquicias y mapea rubro → problema
# ============================================================

import re
from config import FRANQUICIAS

# ---------------------------------------------------------------
#  Mapa rubro → contexto para el mensaje
#  Cada entrada tiene:
#    - problema:  el dolor más frecuente del sector
#    - lo_que_hago: cómo les ayudas TÚ (en lenguaje de no-técnico)
#    - tono: ayuda al modelo a calibrar el registro
# ---------------------------------------------------------------
RUBRO_CONTEXT = {
    "peluqueria": {
        "problema": (
            "Muchas peluquerías pierden clientas porque el teléfono está ocupado "
            "o nadie coge, o porque la dueña está cortando el pelo y no puede "
            "contestar WhatsApp a tiempo. Las citas se escapan sin que se den cuenta."
        ),
        "lo_que_hago": (
            "Puedo montar un sistema que responde automáticamente los WhatsApp "
            "fuera de horario, gestiona las reservas y avisa al cliente el día anterior "
            "para que no haya cancelaciones de última hora. Sin contratar a nadie más."
        ),
        "tono": "cercano, como si hablaras con la dueña directamente",
    },
    "inmobiliaria": {
        "problema": (
            "Los agentes independientes pierden tiempo respondiendo siempre las mismas "
            "preguntas de clientes (precio, metros, zona) y a veces un lead no contestado "
            "24h ya se fue a otra agencia. El seguimiento manual se olvida."
        ),
        "lo_que_hago": (
            "Puedo automatizar el primer contacto con cada lead, mandar fichas de pisos "
            "personalizadas por WhatsApp o email, y crear un sistema de recordatorio "
            "para no perder ningún seguimiento. Todo sin tocar tú el ordenador."
        ),
        "tono": "profesional pero directo, sin tecnicismos",
    },
    "gestoria": {
        "problema": (
            "Las gestorías manejan decenas de clientes con documentos en Excel, "
            "emails y carpetas que a veces se mezclan. Recopilar información a cada "
            "cliente por separado lleva horas que se podrían dedicar a otra cosa."
        ),
        "lo_que_hago": (
            "Puedo organizar y cruzar automáticamente los datos de tus clientes, "
            "convertir esos excels a informes PDF limpios, y preparar recordatorios "
            "automáticos para fechas clave de impuestos. Sin cambiar cómo trabajas."
        ),
        "tono": "formal pero accesible, como un colega de confianza",
    },
    "centro de estetica": {
        "problema": (
            "Los centros de estética suelen depender de que la recepcionista esté "
            "disponible para agendar. Fuera de horario o en horas pico, muchas clientas "
            "mandan un mensaje y si no hay respuesta rápida, buscan otro sitio."
        ),
        "lo_que_hago": (
            "Puedo poner un asistente automático que responde a cualquier hora, "
            "agenda citas directamente y manda confirmaciones. La clienta siente "
            "que hay alguien al otro lado aunque sea domingo a las 10 de la noche."
        ),
        "tono": "amable y cálido, como hablarías con la encargada del centro",
    },
}

# ---------------------------------------------------------------
#  Funciones
# ---------------------------------------------------------------

def es_franquicia(nombre: str, web: str = "", facebook: str = "") -> bool:
    """Devuelve True si el negocio parece franquicia o gran grupo."""
    texto = " ".join([nombre, web, facebook]).lower()
    for f in FRANQUICIAS:
        if f.lower() in texto:
            return True
    # Señales adicionales en el nombre
    patrones_franquicia = [
        r"\bgrupo\b", r"\bcorporaci[oó]n\b", r"\bcadena\b",
        r"\bnacional\b", r"\binternacional\b", r"\bfranchise\b",
        r"\bfranchis[ei]\b",
    ]
    for pat in patrones_franquicia:
        if re.search(pat, nombre.lower()):
            return True
    return False


def get_context(rubro: str) -> dict:
    """Devuelve el contexto del rubro o un genérico si no está mapeado."""
    rubro_clean = rubro.strip().lower()
    if rubro_clean in RUBRO_CONTEXT:
        return RUBRO_CONTEXT[rubro_clean]
    # Genérico de fallback
    return {
        "problema": (
            "Muchos negocios pequeños pierden tiempo en tareas manuales repetitivas "
            "que podrían automatizarse: responder siempre lo mismo, copiar datos "
            "de un sitio a otro, preparar informes a mano."
        ),
        "lo_que_hago": (
            "Puedo identificar qué tareas te están robando más tiempo y montar "
            "una solución sencilla que las haga sola, sin que tengas que aprender "
            "nada técnico ni cambiar cómo trabajas."
        ),
        "tono": "directo y claro, sin tecnicismos",
    }
