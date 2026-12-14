#!/usr/bin/env python3
"""Altas, cambios y bajas en Keycloak a partir de un CSV de RR. HH.

Uso:  python3 test.py
Lee KC_CLIENT_SECRET del archivo .env que está junto al script.
"""
import csv
import os
import secrets
import string
import sys
from datetime import datetime
from pathlib import Path

import requests

CARPETA = Path(__file__).resolve().parent


def cargar_env():
    """Carga las líneas CLAVE=valor del .env sin pisar variables ya definidas."""
    ruta = CARPETA / ".env"
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip().strip("\"'"))


cargar_env()

PRUEBAS = {
    "1": ("Alta de un empleado", "prueba1_alta.csv"),
    "2": ("Cambio de área", "prueba2_cambio.csv"),
    "3": ("Baja inmediata", "prueba3_baja.csv"),
}

KC_URL = os.getenv("KC_URL", "http://localhost:8080")
REALM = os.getenv("KC_REALM", "istmo")
CLIENT_ID = os.getenv("KC_CLIENT_ID", "script-provisioner")
ADMIN = f"{KC_URL}/admin/realms/{REALM}"

http = requests.Session()

# --- Colores ANSI (misma paleta que BashCheck) ---
GREEN, RED, YELL = "\033[1;92m", "\033[1;91m", "\033[1;93m"
BLUE, PURPLE, CYAN = "\033[1;94m", "\033[1;95m", "\033[1;96m"
GRAY, REST = "\033[1;90m", "\033[0m"

ETIQUETAS = {
    "ALTA": (GREEN, "+"),
    "CAMBIO": (CYAN, "*"),
    "BAJA": (RED, "-"),
    "OK": (GREEN, "+"),
    "AVISO": (YELL, "!"),
    "ERROR": (RED, "!"),
}

LOGO = r"""    ____     __
   /  _/____/ /_____ ___  ____
   / // ___/ __/ __ `__ \/ __ \
 _/ /(__  ) /_/ / / / / / /_/ /
/___/____/\__/_/ /_/ /_/\____/
--
    _______    __  ___
   /  _/   |  /  |/  /
   / // /| | / /|_/ /
 _/ // ___ |/ /  / /
/___/_/  |_/_/  /_/"""


def log(mensaje):
    tipo, _, detalle = mensaje.partition(" ")
    color, signo = ETIQUETAS.get(tipo, (GRAY, "*"))
    print(f"   {GRAY}{datetime.now():%H:%M:%S}{REST} {color}[{signo}] {tipo:<7}{REST}{detalle.strip()}")


def linea(color=GRAY):
    print(f"{color}{'=' * 64}{REST}")


def mostrar_logo():
    os.system("cls" if os.name == "nt" else "clear")
    izquierda, derecha = LOGO.split("\n--\n")
    ancho = max(len(l) for l in izquierda.splitlines()) + 1
    print()
    for a, b in zip(izquierda.splitlines(), derecha.splitlines()):
        print(f"    {YELL}{a:<{ancho}}{BLUE}{b}{REST}")
    print(f"\n       {GRAY}Módulo{REST}   {PURPLE}Altas, cambios y bajas en Keycloak{REST}")
    print(f"       {GRAY}Realm{REST}    {CYAN}{REALM}{REST}")
    print(f"       {GRAY}Autor{REST}    {YELL}Isaac Muñoz | @rgkue{REST}\n")


def mostrar_menu():
    mostrar_logo()
    linea(GREEN)
    for numero, (titulo, archivo) in PRUEBAS.items():
        print(f"   {CYAN}[{numero}]{REST} {titulo:<26} {GRAY}{archivo}{REST}")
    print(f"   {RED}[0]{REST} Salir")
    linea(GREEN)


def mostrar_estado(nombre):
    """Consulta a Keycloak cómo quedó la cuenta."""
    u = buscar_usuario(nombre)
    if not u:
        print(f"   {GRAY}{nombre}: sin cuenta{REST}")
        return
    grupos = [g["name"] for g in api("GET", f"/users/{u['id']}/groups").json()]
    cuenta = f"{GREEN}HABILITADA{REST}" if u["enabled"] else f"{RED}DESHABILITADA{REST}"
    print(f"   {GRAY}Usuario{REST} {BLUE}{nombre}{REST}   {GRAY}Cuenta{REST} {cuenta}   "
          f"{GRAY}Grupos{REST} {YELL}{', '.join(grupos) or 'ninguno'}{REST}")


def api(metodo, ruta, **kwargs):
    """Llama a la API de administración y falla si Keycloak devuelve error."""
    r = http.request(metodo, f"{ADMIN}{ruta}", timeout=10, **kwargs)
    if not r.ok:
        raise RuntimeError(f"{metodo} {ruta} -> {r.status_code}: {r.text}")
    return r


def autenticar(secreto):
    r = requests.post(
        f"{KC_URL}/realms/{REALM}/protocol/openid-connect/token",
        data={
            "grant_type": "client_credentials",
            "client_id": CLIENT_ID,
            "client_secret": secreto,
        },
        timeout=10,
    )
    if not r.ok:
        raise RuntimeError(f"No se pudo autenticar ({r.status_code}): {r.text}")
    http.headers["Authorization"] = f"Bearer {r.json()['access_token']}"


def clave_temporal():
    """Contraseña aleatoria que cumple la política del realm."""
    grupos = [string.ascii_uppercase, string.ascii_lowercase, string.digits, "!@#$%*?"]
    clave = [secrets.choice(g) for g in grupos]
    clave += [secrets.choice("".join(grupos)) for _ in range(12)]
    secrets.SystemRandom().shuffle(clave)
    return "".join(clave)


def buscar_usuario(usuario):
    r = api("GET", "/users", params={"username": usuario, "exact": "true"}).json()
    return r[0] if r else None


def crear(fila):
    clave = clave_temporal()
    r = api("POST", "/users", json={
        "username": fila["usuario"],
        "firstName": fila["nombre"],
        "lastName": fila["apellido"],
        "email": fila["correo"],
        "emailVerified": True,
        "enabled": True,
        "requiredActions": ["UPDATE_PASSWORD", "CONFIGURE_TOTP"],
        "credentials": [{"type": "password", "value": clave, "temporary": True}],
    })
    log(f"ALTA    {fila['usuario']}: cuenta creada, clave temporal: {clave}")
    return r.headers["Location"].rsplit("/", 1)[-1]


def actualizar(usuario, **cambios):
    usuario.update(cambios)
    api("PUT", f"/users/{usuario['id']}", json=usuario)


def ajustar_grupos(uid, nombre, deseado, ids):
    """Deja al usuario solo en el grupo deseado (None = en ninguno)."""
    actuales = {g["name"] for g in api("GET", f"/users/{uid}/groups").json()}
    for grupo in actuales - {deseado}:
        api("DELETE", f"/users/{uid}/groups/{ids[grupo]}")
        log(f"CAMBIO  {nombre}: sale de {grupo}")
    if deseado and deseado not in actuales:
        api("PUT", f"/users/{uid}/groups/{ids[deseado]}")
        log(f"CAMBIO  {nombre}: entra a {deseado}")


def procesar(fila, ids):
    nombre = fila["usuario"]
    estado = fila["estado"].lower()
    usuario = buscar_usuario(nombre)

    if estado == "baja":
        if not usuario:
            log(f"AVISO   {nombre}: no existe, nada que dar de baja")
            return
        actualizar(usuario, enabled=False)
        api("POST", f"/users/{usuario['id']}/logout")
        ajustar_grupos(usuario["id"], nombre, None, ids)
        log(f"BAJA    {nombre}: cuenta deshabilitada y sesiones cerradas")
        return

    if estado != "activo":
        raise ValueError(f"estado desconocido: {estado}")
    if fila["grupo"] not in ids:
        raise ValueError(f"el grupo {fila['grupo']} no existe")

    if usuario:
        uid = usuario["id"]
        if not usuario["enabled"]:
            actualizar(usuario, enabled=True)
            log(f"ALTA    {nombre}: cuenta reactivada")
    else:
        uid = crear(fila)
    ajustar_grupos(uid, nombre, fila["grupo"], ids)
    log(f"OK      {nombre}: activo en {fila['grupo']}")


def ejecutar(titulo, archivo, secreto):
    with open(CARPETA / archivo, newline="", encoding="utf-8-sig") as f:
        filas = list(csv.DictReader(f))

    print()
    linea(GREEN)
    print(f"   {GRAY}Operación:{REST} {CYAN}{titulo}{REST}")
    print(f"   {GRAY}Archivo:{REST}   {CYAN}{archivo}{REST}")
    linea(GREEN)
    print(f"\n   {YELL}Solicitud de RR. HH.{REST}\n")
    print(f"   {GRAY}{'EMPLEADO':<24}{'ÁREA':<16}ESTADO{REST}")
    for fila in filas:
        color = RED if fila["estado"].lower() == "baja" else GREEN
        empleado = f"{fila['nombre']} {fila['apellido']}"
        print(f"   {empleado:<24}{fila['grupo']:<16}{color}{fila['estado']}{REST}")
    input(f"\n   {GRAY}Enter para aplicar en Keycloak...{REST}")
    print()

    autenticar(secreto)  # token nuevo en cada prueba: expira en pocos minutos
    ids = {g["name"]: g["id"] for g in api("GET", "/groups").json()}
    for fila in filas:
        try:
            procesar(fila, ids)
        except (RuntimeError, ValueError) as e:
            log(f"ERROR {fila['usuario']}: {e}")

    print()
    linea()
    print(f"   {YELL}Estado actual en Keycloak{REST}")
    for fila in filas:
        mostrar_estado(fila["usuario"])
    linea()


def main():
    secreto = os.getenv("KC_CLIENT_SECRET")
    if not secreto:
        sys.exit(f"{RED}[!]{REST} Falta KC_CLIENT_SECRET en {CARPETA / '.env'}")

    while True:
        mostrar_menu()
        opcion = input(f"\n   {PURPLE}istmo-iam >{REST} ").strip()

        if opcion == "0":
            break
        if opcion not in PRUEBAS:
            continue
        try:
            ejecutar(*PRUEBAS[opcion], secreto)
        except (OSError, RuntimeError, requests.RequestException) as e:
            log(f"ERROR {e}")
        input(f"\n   {GRAY}Enter para volver al menú...{REST}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(f"\n\n{RED}[!]{REST}{YELL} Cancelando operación...{REST}")
