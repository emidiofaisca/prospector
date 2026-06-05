#!/usr/bin/env python3
# ============================================================
#  preview_demo.py — Muestra cómo quedarían los mensajes
#  SIN llamar a la API. Solo para ver el formato y el tono.
#  Uso: python preview_demo.py
# ============================================================

import csv
import random
from pathlib import Path
from config import TU_NOMBRE, TU_EMAIL, TU_WHATSAPP, TU_WEB

CSV_PATH = Path("negocios_madrid_enriquecido.csv")

# ---------------------------------------------------------------
#  Mensajes de ejemplo por rubro (escritos a mano, sin API)
#  Así es exactamente cómo quedarían los mensajes reales
# ---------------------------------------------------------------

EJEMPLOS = {
    "peluqueria": {
        "email": {
            "asunto": "Una idea para no perder reservas",
            "cuerpo": f"""Hola,

Vi que {{nombre}} tiene muy buenas valoraciones en Google — {{nval}} reseñas con un {{rating}} es algo que no se consigue sin trabajar bien.

Te escribo porque me dedico a ayudar a peluquerías a no perder citas. La mayoría del tiempo el problema no es la calidad del trabajo, sino que cuando estás con las manos ocupadas no puedes contestar el WhatsApp a tiempo, y esa clienta que preguntó acaba llamando a otro sitio.

Lo que hago es montar un sistema que responde automáticamente fuera de horario, confirma las citas el día anterior y avisa cuando alguien cancela — todo sin que tengas que tocar nada.

Si te suena a algo que podría ayudarte en {{nombre}}, me cuentas y te explico cómo funcionaría en tu caso concreto.

Si quieres echarle un vistazo a lo que hago: {TU_WEB}

{TU_NOMBRE}
{TU_EMAIL}""",
        },
        "whatsapp": {
            "cuerpo": f"""Hola, soy {TU_NOMBRE}.

Vi {{nombre}} en Google y quería preguntarte algo rápido: ¿te pasa que pierdes reservas porque no puedes contestar el WhatsApp mientras trabajas?

Es el problema más común en peluquerías. Monto sistemas que responden solos y confirman citas sin que tengas que estar pendiente.

Si te interesa saber cómo funciona, aquí te cuento más: {TU_WEB}

{TU_NOMBRE} — {TU_WHATSAPP}""",
        },
    },
    "gestoria": {
        "email": {
            "asunto": "Algo que podría ayudarte con los excels de clientes",
            "cuerpo": f"""Estimado/a,

Me pongo en contacto con {{nombre}} porque me dedico a ayudar a gestorías a ahorrar tiempo en las tareas más repetitivas del día a día.

Lo que más escucho en este sector es que recopilar documentación de cada cliente lleva horas: perseguir emails, copiar datos de un sitio a otro, preparar informes a mano. Tiempo que sale del margen.

Lo que hago es organizar ese flujo para que la información llegue sola, ordenada y sin errores. Sin cambiar cómo trabajan, sin aprender nada nuevo.

Si le parece que puede ser útil para {{nombre}}, estaré encantado de explicarle en detalle cómo funcionaría.

Puede ver ejemplos de lo que hago aquí: {TU_WEB}

{TU_NOMBRE}
{TU_EMAIL}""",
        },
        "whatsapp": {
            "cuerpo": f"""Hola, soy {TU_NOMBRE}.

Me dedico a ayudar a gestorías a reducir el tiempo que se pierde recopilando documentación y organizando excels de clientes.

Si en {{nombre}} ese es un problema habitual, puedo contarle cómo lo resuelvo en otros despachos.

Más info: {TU_WEB}

{TU_NOMBRE} — {TU_WHATSAPP}""",
        },
    },
    "inmobiliaria": {
        "email": {
            "asunto": "Una herramienta que puede ahorrarte tiempo con leads",
            "cuerpo": f"""Hola,

Te escribo porque trabajo con agentes inmobiliarios independientes en Madrid ayudándoles a no perder leads por falta de respuesta rápida.

El problema que me cuentan casi siempre es el mismo: estás en una visita, llega una consulta por el portal, y cuando puedes contestar ya han llamado a otra agencia. Un lead que no recibe respuesta en menos de una hora casi siempre se pierde.

Lo que monto es un sistema que responde automáticamente con la información del piso, agenda visitas y te avisa al móvil en el momento — para que {{nombre}} esté siempre el primero en responder.

Si quieres que te explique cómo funcionaría en tu caso: {TU_WEB}

{TU_NOMBRE}
{TU_EMAIL}""",
        },
        "whatsapp": {
            "cuerpo": f"""Hola, soy {TU_NOMBRE}.

Trabajo con agentes inmobiliarios para que ningún lead se enfríe mientras están en visitas.

¿Te ha pasado en {{nombre}} perder un cliente por no poder contestar a tiempo?

Te cuento cómo lo resuelvo: {TU_WEB}

{TU_NOMBRE} — {TU_WHATSAPP}""",
        },
    },
    "centro de estetica": {
        "email": {
            "asunto": "Una forma de no perder citas fuera de horario",
            "cuerpo": f"""Hola,

Vi {{nombre}} en Google y me llamó la atención las valoraciones que tenéis — se nota que cuidan mucho a las clientas.

Te escribo porque me dedico a ayudar a centros de estética a no perder citas fuera del horario de atención. El problema más frecuente es que alguien manda un mensaje a las 10 de la noche queriendo reservar, y si no hay respuesta antes de que abras al día siguiente, ya buscó otro sitio.

Lo que hago es poner un asistente que responde a cualquier hora, agenda directamente y manda confirmación automática. La clienta siente que hay alguien al otro lado aunque sea domingo.

Si te interesa para {{nombre}}, me cuentas y te digo si encaja: {TU_WEB}

{TU_NOMBRE}
{TU_EMAIL}""",
        },
        "whatsapp": {
            "cuerpo": f"""Hola, soy {TU_NOMBRE}.

¿En {{nombre}} os pasa que perdéis reservas porque alguien escribe fuera de horario y no hay respuesta hasta el día siguiente?

Monto sistemas que responden y agendan solos a cualquier hora.

Si quieres ver cómo funciona: {TU_WEB}

{TU_NOMBRE} — {TU_WHATSAPP}""",
        },
    },
}


def cargar_negocio_ejemplo(rubro: str) -> dict:
    """Carga un negocio real del CSV para la demo."""
    if not CSV_PATH.exists():
        return {
            "Nombre": "Peluquería Ejemplo",
            "Tipo": rubro,
            "Zona": "Salamanca, Madrid",
            "Rating": "4.8",
            "Num_Valoraciones": "127",
            "Email": "ejemplo@email.com",
            "Telefono": "+34600000000",
        }

    with open(CSV_PATH, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("Tipo", "").strip().lower() == rubro.lower():
                # Tomar uno que tenga email y rating
                if row.get("Email_PW") and row.get("Rating"):
                    return row
    return {}


def mostrar_preview(rubro: str):
    negocio = cargar_negocio_ejemplo(rubro)
    nombre  = negocio.get("Nombre", "tu negocio")
    rating  = negocio.get("Rating", "4.8")
    nval    = negocio.get("Num_Valoraciones", "150")
    email   = negocio.get("Email_PW") or negocio.get("Email", "contacto@negocio.com")
    tel     = negocio.get("WhatsApp_PW") or negocio.get("Telefono", "+34600000000")

    ejemplos_rubro = EJEMPLOS.get(rubro.lower(), EJEMPLOS["peluqueria"])

    print(f"\n{'═'*60}")
    print(f"  NEGOCIO REAL DEL CSV: {nombre}")
    print(f"  Zona: {negocio.get('Zona','Madrid')}")
    print(f"  Rating: {rating}/5 ({nval} valoraciones)")
    print(f"{'═'*60}")

    # EMAIL
    print(f"\n📧 MENSAJE POR EMAIL → {email}")
    print(f"{'─'*60}")
    ej_email = ejemplos_rubro["email"]
    asunto   = ej_email["asunto"]
    cuerpo   = ej_email["cuerpo"].replace("{nombre}", nombre).replace("{rating}", rating).replace("{nval}", nval)
    print(f"ASUNTO: {asunto}\n")
    print(cuerpo)

    # WHATSAPP
    print(f"\n{'─'*60}")
    print(f"\n💬 MENSAJE POR WHATSAPP → {tel}")
    print(f"{'─'*60}\n")
    ej_wa  = ejemplos_rubro["whatsapp"]
    cuerpo_wa = ej_wa["cuerpo"].replace("{nombre}", nombre)
    print(cuerpo_wa)
    print(f"\n{'═'*60}")
    print("\n⚠️  ESTO ES UNA DEMO — no se ha enviado nada ni gastado créditos")
    print("    Cuando cargues créditos en Anthropic, los mensajes reales")
    print("    serán personalizados por IA para cada negocio específico.\n")


if __name__ == "__main__":
    rubros = ["peluqueria", "gestoria", "inmobiliaria", "centro de estetica"]

    print("\n🔍 PREVIEW DE MENSAJES — Sin coste, sin envíos")
    print("   Negocio real de tu CSV + mensaje de ejemplo\n")

    for rubro in rubros:
        mostrar_preview(rubro)
        input("\n  → Pulsa ENTER para ver el siguiente rubro...\n")

    print("✅ Preview completado.\n")
