#!/usr/bin/env python3
# ============================================================
#  main.py — Orquestador principal del sistema de outreach
#  Uso:  python main.py
#        python main.py --solo-email
#        python main.py --solo-whatsapp
#        python main.py --preview (muestra mensajes sin enviar)
#        python main.py --rubro peluqueria
# ============================================================

import csv
import sys
import argparse
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

from config import RUBROS_ACTIVOS
from classifier import es_franquicia
from message_generator import generar_mensaje
from sender.email_sender import enviar_email, get_mejor_email
from sender.whatsapp_sender import enviar_whatsapp, get_mejor_whatsapp
from queue_manager import (
    puede_enviar, registrar_envio, ya_contactado,
    esperar_entre_envios, resumen_hoy,
)

# ---------------------------------------------------------------
#  Configuración de argumentos
# ---------------------------------------------------------------
parser = argparse.ArgumentParser(description="Sistema de outreach personalizado")
parser.add_argument("--solo-email",    action="store_true", help="Enviar solo por email")
parser.add_argument("--solo-whatsapp", action="store_true", help="Enviar solo por WhatsApp")
parser.add_argument("--preview",       action="store_true", help="Ver mensajes sin enviar")
parser.add_argument("--rubro",         type=str,            help="Filtrar por rubro específico")
parser.add_argument("--max",           type=int,            help="Máximo de envíos en esta ejecución")
parser.add_argument("--csv",           type=str,            default="negocios_madrid_enriquecido.csv",
                                                            help="Ruta al CSV de negocios")
args = parser.parse_args()

CSV_PATH = Path(args.csv)

# ---------------------------------------------------------------
#  Helpers de impresión
# ---------------------------------------------------------------
def separador():
    print("\n" + "─" * 58 + "\n")

def print_resumen():
    r = resumen_hoy()
    print(f"\n📊 Resumen del día {r['fecha']}")
    print(f"   Emails enviados:    {r['emails_hoy']} / {r['max_email']}")
    print(f"   WhatsApp enviados:  {r['wa_hoy']} / {r['max_wa']}")
    print(f"   Total hoy:          {r['total_hoy']}")


# ---------------------------------------------------------------
#  Carga de negocios
# ---------------------------------------------------------------
def cargar_negocios() -> list:
    rubros_filtro = [args.rubro.lower()] if args.rubro else RUBROS_ACTIVOS

    if not CSV_PATH.exists():
        print(f"❌ No encuentro el archivo: {CSV_PATH}")
        print(f"   Asegúrate de que el CSV está en la misma carpeta que main.py")
        sys.exit(1)

    negocios = []
    with open(CSV_PATH, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("Tipo", "").strip().lower() in rubros_filtro:
                negocios.append(row)

    print(f"✅ Cargados {len(negocios)} negocios de los rubros: {', '.join(rubros_filtro)}")
    return negocios


# ---------------------------------------------------------------
#  Procesamiento de un negocio
# ---------------------------------------------------------------
def procesar_negocio(negocio: dict, preview: bool = False):
    nombre = negocio.get("Nombre", "(sin nombre)")
    tipo   = negocio.get("Tipo", "")

    # Detectar franquicia
    if es_franquicia(nombre, negocio.get("Web",""), negocio.get("Facebook","")):
        print(f"⏭️  [{tipo}] {nombre} — FRANQUICIA, omitiendo")
        return

    print(f"\n🏪 [{tipo}] {nombre}")

    canales_a_usar = []

    if not args.solo_whatsapp:
        email = get_mejor_email(negocio)
        if email and puede_enviar("email") and not ya_contactado(negocio, "email"):
            canales_a_usar.append(("email", email))
        elif not email:
            print(f"   📧 Sin email disponible")
        elif not puede_enviar("email"):
            print(f"   📧 Límite diario de email alcanzado")

    if not args.solo_email:
        wa = get_mejor_whatsapp(negocio)
        if wa and puede_enviar("whatsapp") and not ya_contactado(negocio, "whatsapp"):
            canales_a_usar.append(("whatsapp", wa))
        elif not wa:
            print(f"   💬 Sin WhatsApp disponible")
        elif not puede_enviar("whatsapp"):
            print(f"   💬 Límite diario de WhatsApp alcanzado")

    if not canales_a_usar:
        print(f"   ⚠️  Sin canales disponibles para este negocio")
        return

    for canal, contacto in canales_a_usar:
        print(f"   ✍️  Generando mensaje por {canal.upper()} ({contacto})...")

        resultado = generar_mensaje(negocio, canal)
        if not resultado["ok"]:
            print(f"   ❌ Error generando mensaje: {resultado.get('error','')}")
            continue

        asunto = resultado["asunto"]
        cuerpo = resultado["cuerpo"]

        if preview:
            print(f"\n   {'─'*50}")
            if asunto:
                print(f"   ASUNTO: {asunto}")
            print(f"   MENSAJE:\n")
            for linea in cuerpo.split("\n"):
                print(f"   {linea}")
            print(f"   {'─'*50}")
            continue  # No enviar en modo preview

        # Enviar
        if canal == "email":
            res = enviar_email(contacto, asunto, cuerpo)
        else:
            res = enviar_whatsapp(contacto, cuerpo)

        ok    = res.get("ok", False)
        error = res.get("error", "")

        if ok:
            print(f"   ✅ Enviado por {canal.upper()} a {contacto}")
        else:
            print(f"   ❌ Error enviando por {canal.upper()}: {error}")

        registrar_envio(canal, negocio, asunto, contacto, ok, error)

        # Pausa anti-spam solo si hay más que enviar
        if canales_a_usar.index((canal, contacto)) < len(canales_a_usar) - 1:
            esperar_entre_envios()


# ---------------------------------------------------------------
#  Main
# ---------------------------------------------------------------
def main():
    print("\n🚀 Sistema de Outreach Personalizado")
    print("=" * 58)

    if args.preview:
        print("👁️  MODO PREVIEW — no se enviará nada\n")

    print_resumen()
    separador()

    negocios = cargar_negocios()

    enviados   = 0
    omitidos   = 0
    con_error  = 0

    for i, negocio in enumerate(negocios):
        # Comprobar límite de esta ejecución
        if args.max and enviados >= args.max:
            print(f"\n🛑 Límite de esta ejecución alcanzado ({args.max} envíos).")
            break

        # Comprobar si se alcanzaron ambos límites diarios
        if not puede_enviar("email") and not puede_enviar("whatsapp"):
            print("\n🛑 Límites diarios alcanzados. Ejecuta mañana.")
            break

        enviados_antes = resumen_hoy()["total_hoy"]
        try:
            procesar_negocio(negocio, preview=args.preview)
        except KeyboardInterrupt:
            print("\n\n⏹️  Interrumpido por el usuario")
            break
        except Exception as e:
            print(f"   ❌ Error inesperado: {e}")
            con_error += 1
            continue

        se_envio = resumen_hoy()["total_hoy"] > enviados_antes
        if se_envio:
            enviados += 1

        # Pausa solo si se envió algo
        if se_envio and not args.preview and i < len(negocios) - 1:
            esperar_entre_envios()

    separador()
    print_resumen()
    print("\n✅ Sesión completada\n")


if __name__ == "__main__":
    main()
