# ============================================================
#  queue_manager.py — Cola, logs, control de límites diarios
# ============================================================

import csv
import json
import os
import time
import random
from datetime import date, datetime
from config import MAX_EMAIL_DIA, MAX_WHATSAPP_DIA, DELAY_MIN_SEG, DELAY_MAX_SEG

LOG_FILE    = "log_envios.csv"
STATE_FILE  = "estado_diario.json"

# Cabeceras del log
LOG_HEADERS = [
    "fecha", "hora", "nombre", "tipo", "zona",
    "canal", "contacto", "asunto", "estado", "error"
]


# ---------------------------------------------------------------
#  Estado diario (cuántos envíos llevamos hoy)
# ---------------------------------------------------------------

def _cargar_estado() -> dict:
    hoy = str(date.today())
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            estado = json.load(f)
        if estado.get("fecha") == hoy:
            return estado
    # Nuevo día → resetear contadores
    return {"fecha": hoy, "emails": 0, "whatsapps": 0, "procesados_ids": []}


def _guardar_estado(estado: dict):
    with open(STATE_FILE, "w") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2)


def puede_enviar(canal: str) -> bool:
    """True si aún no se alcanzó el límite diario del canal."""
    estado = _cargar_estado()
    if canal == "email":
        return estado["emails"] < MAX_EMAIL_DIA
    elif canal == "whatsapp":
        return estado["whatsapps"] < MAX_WHATSAPP_DIA
    return False


def registrar_envio(canal: str, negocio: dict, asunto: str, contacto: str, ok: bool, error: str = ""):
    """Registra el envío en el log CSV y actualiza el estado diario."""
    estado = _cargar_estado()

    # Actualizar contador
    if canal == "email":
        estado["emails"] += 1
    elif canal == "whatsapp":
        estado["whatsapps"] += 1

    # Marcar negocio como procesado (por nombre+tipo)
    uid = f"{negocio.get('Nombre','')}_{canal}"
    if uid not in estado["procesados_ids"]:
        estado["procesados_ids"].append(uid)

    _guardar_estado(estado)

    # Escribir en CSV
    fila = {
        "fecha":    str(date.today()),
        "hora":     datetime.now().strftime("%H:%M:%S"),
        "nombre":   negocio.get("Nombre", ""),
        "tipo":     negocio.get("Tipo", ""),
        "zona":     negocio.get("Zona", ""),
        "canal":    canal,
        "contacto": contacto,
        "asunto":   asunto,
        "estado":   "OK" if ok else "ERROR",
        "error":    error,
    }

    escribir_cabecera = not os.path.exists(LOG_FILE)
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_HEADERS)
        if escribir_cabecera:
            writer.writeheader()
        writer.writerow(fila)


def ya_contactado(negocio: dict, canal: str) -> bool:
    """True si ya se envió a este negocio por este canal (histórico completo)."""
    # Primero comprueba el estado de hoy (rápido)
    estado = _cargar_estado()
    uid = f"{negocio.get('Nombre','')}_{canal}"
    if uid in estado["procesados_ids"]:
        return True
    # Luego comprueba el log permanente
    nombre = negocio.get("Nombre", "").strip().lower()
    if not nombre or not os.path.exists(LOG_FILE):
        return False
    with open(LOG_FILE, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            if (fila.get("nombre", "").strip().lower() == nombre
                    and fila.get("canal", "") == canal
                    and fila.get("estado", "") == "OK"):
                return True
    return False


def esperar_entre_envios():
    """Pausa aleatoria entre DELAY_MIN_SEG y DELAY_MAX_SEG segundos."""
    segundos = random.randint(DELAY_MIN_SEG, DELAY_MAX_SEG)
    print(f"  ⏳ Esperando {segundos}s antes del siguiente envío...")
    time.sleep(segundos)


def resumen_hoy() -> dict:
    """Devuelve el resumen del día actual."""
    estado = _cargar_estado()
    return {
        "fecha":        estado["fecha"],
        "emails_hoy":   estado["emails"],
        "wa_hoy":       estado["whatsapps"],
        "max_email":    MAX_EMAIL_DIA,
        "max_wa":       MAX_WHATSAPP_DIA,
        "total_hoy":    estado["emails"] + estado["whatsapps"],
    }


def leer_log() -> list:
    """Devuelve todas las filas del log como lista de dicts."""
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, encoding="utf-8") as f:
        return list(csv.DictReader(f))
