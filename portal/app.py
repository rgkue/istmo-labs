import os, secrets, time
from datetime import datetime
from urllib.parse import urlencode

import requests
from authlib.integrations.flask_client import OAuth
from authlib.jose import jwt
from flask import Flask, abort, g, redirect, render_template, request, session, url_for

from data import MODULES, TABLAS

KC = os.environ.get("KEYCLOAK_URL", "http://192.168.0.11:8080")
REALM = os.environ.get("KEYCLOAK_REALM", "istmo")
REVALIDAR = int(os.environ.get("REVALIDAR_SEGUNDOS", "30"))
ROLES_APP = {"dev", "admin-ti", "rrhh", "finanzas", "ventas", "contratista", "auditor", "cau"}

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]
oauth = OAuth(app)
oauth.register(
    "kc",
    client_id=os.environ.get("OIDC_CLIENT_ID", "portal-istmo"),
    client_secret=os.environ["OIDC_CLIENT_SECRET"],
    server_metadata_url=f"{KC}/realms/{REALM}/.well-known/openid-configuration",
    client_kwargs={"scope": "openid profile email"},
)

SESIONES = {}    # sid -> datos de sesión; los tokens viven aquí, no en la cookie
AUDITORIA = []   # registro de accesos que lee el módulo Auditoría
PUBLICAS = {"static", "inicio_publico", "login", "callback", "logout"}


def audit(usuario, evento, detalle=""):
    AUDITORIA.insert(0, [datetime.now().strftime("%H:%M:%S"), usuario, evento, detalle])
    del AUDITORIA[200:]


def leer_roles(tok):
    """Roles y grupos del access token, con la firma verificada contra el JWKS de Keycloak."""
    claims = jwt.decode(tok["access_token"], oauth.kc.fetch_jwk_set())
    claims.validate()
    roles = claims.get("realm_access", {}).get("roles", [])
    return [r for r in roles if r in ROLES_APP], claims.get("groups", [])


def refrescar(s):
    """Pide tokens nuevos. Si Keycloak los niega, el usuario ya no tiene sesión válida."""
    try:
        meta = oauth.kc.load_server_metadata()
        r = requests.post(meta["token_endpoint"], timeout=5, data={
            "grant_type": "refresh_token", "refresh_token": s["tok"]["refresh_token"],
            "client_id": oauth.kc.client_id, "client_secret": oauth.kc.client_secret})
        if r.status_code != 200:
            return False
        s["tok"].update(r.json())
        s["roles"], s["grupos"] = leer_roles(s["tok"])   # un cambio de grupo se refleja aquí
        s["revisado"] = time.time()
        return True
    except requests.RequestException:
        return False


def permitido(m, roles):
    return bool(set(m["roles"]) & set(roles))


@app.before_request
def proteger():
    if request.endpoint in PUBLICAS or request.endpoint is None:
        return
    s = SESIONES.get(session.get("sid"))
    if not s:
        return redirect(url_for("login"))
    if time.time() - s["revisado"] > REVALIDAR and not refrescar(s):
        audit(s["usuario"], "SESION_REVOCADA", "Keycloak ya no reconoce la sesión")
        SESIONES.pop(session.pop("sid"), None)
        return render_template("mensaje.html", titulo="Tu sesión terminó",
                               texto="Tu acceso fue revocado o la sesión expiró. Si crees que es un error, escribe a Soporte.",
                               entrar=True), 401
    g.s = s


@app.context_processor
def contexto():
    s = g.get("s")
    return {"s": s, "nav": [m for m in MODULES if s and permitido(m, s["roles"])]}


@app.route("/")
def inicio_publico():
    if session.get("sid") in SESIONES:
        return redirect(url_for("panel"))
    return render_template("landing.html")


@app.route("/login")
def login():
    return oauth.kc.authorize_redirect(url_for("callback", _external=True))


@app.route("/callback")
def callback():
    tok = oauth.kc.authorize_access_token()
    u = tok["userinfo"]
    roles, grupos = leer_roles(tok)
    sid = secrets.token_urlsafe(24)
    SESIONES[sid] = {"tok": tok, "usuario": u.get("preferred_username"), "nombre": u.get("name") or u.get("preferred_username"),
                     "email": u.get("email", ""), "roles": roles, "grupos": grupos,
                     "inicio": time.time(), "revisado": time.time()}
    session["sid"] = sid
    audit(u.get("preferred_username"), "LOGIN", ", ".join(roles) or "sin roles")
    return redirect(url_for("panel"))


@app.route("/logout")
def logout():
    s = SESIONES.pop(session.pop("sid", None), None)
    if not s:
        return redirect(url_for("inicio_publico"))
    audit(s["usuario"], "LOGOUT")
    meta = oauth.kc.load_server_metadata()
    q = urlencode({"id_token_hint": s["tok"]["id_token"],
                   "post_logout_redirect_uri": url_for("inicio_publico", _external=True)})
    return redirect(meta["end_session_endpoint"] + "?" + q)


@app.route("/panel")
def panel():
    return render_template("panel.html", hora=datetime.now().hour)


@app.route("/modulo/<slug>")
def modulo(slug):
    m = next((m for m in MODULES if m["slug"] == slug), None)
    if not m:
        abort(404)
    if not permitido(m, g.s["roles"]):
        audit(g.s["usuario"], "ACCESO_DENEGADO", slug)
        return render_template("mensaje.html", titulo="No tienes acceso a este módulo",
                               texto=f"{m['titulo']} requiere un rol que tu cuenta no tiene. El intento quedó registrado.",
                               entrar=False), 403
    t = TABLAS.get(slug) or {"cols": ["Hora", "Usuario", "Evento", "Detalle"], "filas": AUDITORIA}
    return render_template("modulo.html", m=m, t=t)


@app.route("/sesion")
def sesion():
    return render_template("sesion.html", revalidar=REVALIDAR, desde=datetime.fromtimestamp(g.s["inicio"]).strftime("%H:%M"))


@app.errorhandler(404)
def no_encontrado(e):
    return render_template("mensaje.html", titulo="No encontramos esa página", texto="Revisa la dirección o vuelve al panel.", entrar=False), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
