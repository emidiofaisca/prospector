# ============================================================
#  config.example.py — Copia este archivo como config.py
#  y rellena tus propios datos
# ============================================================

# --- TUS DATOS ---
TU_NOMBRE      = "Tu Nombre"
TU_SERVICIO    = "automatización con Python e IA"
TU_EMAIL       = "tu@email.com"
TU_WHATSAPP    = "+34600000000"
TU_WEB         = "https://tuweb.com"

# --- GMAIL SMTP ---
# Necesitas una Contraseña de Aplicación (no tu contraseña normal):
# https://myaccount.google.com/apppasswords
GMAIL_USER     = "tu@gmail.com"
GMAIL_PASSWORD = "xxxx xxxx xxxx xxxx"

# --- WHATSAPP (elige uno) ---
# Opción A: Twilio WhatsApp API (recomendado)
TWILIO_SID     = ""
TWILIO_TOKEN   = ""
TWILIO_FROM    = "whatsapp:+14155238886"

# Opción B: CallMeBot (gratis, solo para pruebas)
CALLMEBOT_PHONE  = ""
CALLMEBOT_APIKEY = ""

# --- ANTHROPIC ---
# Obtén tu clave en: https://console.anthropic.com
ANTHROPIC_KEY  = "sk-ant-..."

# --- CONTROL DE ENVÍOS ---
MAX_EMAIL_DIA      = 20
MAX_WHATSAPP_DIA   = 20
DELAY_MIN_SEG      = 120
DELAY_MAX_SEG      = 300

# --- RUBROS A PROCESAR ---
RUBROS_ACTIVOS = ["peluqueria", "inmobiliaria", "gestoria", "centro de estetica"]

# --- FRANQUICIAS Y GRUPOS CONOCIDOS (omitir) ---
FRANQUICIAS = [
    "remax", "re/max", "century 21", "era inmobiliaria", "look & find",
    "red piso", "gilmar", "engel", "coldwell banker", "sotheby",
    "donpiso", "habitaclia", "pisos.com", "idealista",
    "jean louis david", "llongueras", "franck provost", "intercoiffure",
    "the style outlets",
    "beauty success", "yves rocher",
    "gesem", "aedas", "deloitte", "kpmg", "pwc", "ernst",
    "grupo", "franquicia", "cadena", "red nacional", "corporación",
]
