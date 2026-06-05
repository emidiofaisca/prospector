# Outreach System

Sistema de prospección por email para autónomos y freelancers. Lee un CSV de negocios locales, filtra los que no interesan (franquicias, sin email, ya contactados), genera un mensaje personalizado por IA para cada uno y lo envía por Gmail.

La idea es simple: en vez de copiar y pegar el mismo texto a 40 sitios, cada mensaje suena como si lo hubieras escrito tú después de mirar un momento ese negocio concreto.

---

## Qué hace exactamente

1. Lee un CSV con negocios (nombre, tipo, zona, email, teléfono, rating, redes sociales...)
2. Filtra franquicias y grandes cadenas automáticamente
3. Salta los negocios que ya fueron contactados (registro permanente, no se repiten)
4. Genera un mensaje personalizado con Claude (Anthropic) adaptado al sector y al negocio
5. Lo envía por Gmail SMTP con un delay aleatorio entre envíos para no parecer spam
6. Guarda un log CSV con todo lo que se envió, cuándo y con qué resultado

---

## Estructura

```
outreach_system/
├── main.py               # Orquestador principal
├── config.py             # Tu configuración (no se sube a git)
├── config.example.py     # Plantilla de configuración
├── classifier.py         # Detecta franquicias, contexto por sector
├── message_generator.py  # Genera mensajes con Claude API
├── queue_manager.py      # Límites diarios, logs, deduplicación
├── preview_demo.py       # Vista previa de mensajes sin llamar a la API
└── sender/
    ├── email_sender.py   # Envío por Gmail SMTP
    └── whatsapp_sender.py # Envío por WhatsApp (Twilio / CallMeBot)
```

---

## Requisitos

- Python 3.10+
- Cuenta Gmail con [Contraseña de Aplicación](https://myaccount.google.com/apppasswords) activada
- API key de [Anthropic](https://console.anthropic.com)

```bash
pip install anthropic httpx requests
# Para WhatsApp via Twilio (opcional):
pip install twilio
```

---

## Configuración

```bash
cp config.example.py config.py
```

Edita `config.py` con tus datos: nombre, email, clave de Gmail, clave de Anthropic y los sectores que quieres trabajar.

---

## Uso

```bash
# Enviar emails a un sector concreto (máximo 10 en esta ejecución)
python main.py --solo-email --rubro inmobiliaria --max 10

# Ver cómo quedarían los mensajes sin enviar nada (usa la API de Claude)
python main.py --solo-email --preview --rubro peluqueria

# Ver ejemplos de mensajes sin llamar a la API ni gastar créditos
python preview_demo.py

# Varios sectores en una sola ejecución
python main.py --solo-email --max 20
```

### Argumentos disponibles

| Argumento | Descripción |
|---|---|
| `--solo-email` | Solo envía por email |
| `--solo-whatsapp` | Solo envía por WhatsApp |
| `--preview` | Muestra los mensajes sin enviar (sí usa la API de Claude) |
| `--rubro` | Filtra por sector (ej: `peluqueria`, `gestoria`) |
| `--max` | Límite de envíos en esta ejecución |
| `--csv` | Ruta al CSV de negocios (por defecto busca en la misma carpeta) |

---

## CSV de negocios

El CSV debe tener estas columnas (las que no existan se ignoran):

```
Tipo, Nombre, Zona, Telefono, Web, Email, Email_PW, Email_RRSS,
WhatsApp_PW, WhatsApp_en_web, WhatsApp_RRSS,
Rating, Num_Valoraciones, Facebook, Instagram
```

`Email_PW` tiene prioridad sobre `Email`, que tiene prioridad sobre `Email_RRSS`. Lo mismo con los números de WhatsApp.

---

## Sectores incluidos

El sistema tiene contexto específico para estos rubros (problema del sector + forma de presentar la solución):

- Peluquería
- Inmobiliaria
- Gestoría / Asesoría
- Centro de estética

Para añadir un sector nuevo, edita el diccionario `RUBRO_CONTEXT` en `classifier.py`.

---

## Límites y seguridad

Los valores por defecto están pensados para no levantar banderas en Gmail:

- 20 emails por día
- Entre 2 y 5 minutos de espera entre envíos
- El delay solo se aplica cuando se envía algo, no cuando se salta un negocio sin email

Se pueden ajustar en `config.py`.

---

## Log de envíos

Cada envío queda registrado en `log_envios.csv` con fecha, hora, negocio, canal, contacto y resultado. Este archivo sirve también como memoria permanente: un negocio que ya aparezca con estado `OK` no se vuelve a contactar aunque ejecutes el script días después.
