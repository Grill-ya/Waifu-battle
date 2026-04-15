import hmac
import hashlib
import base64
import time
import os
import streamlit as st
from streamlit_cookies_controller import CookieController
from supabase import create_client, Client
import bcrypt
import secrets
import smtplib
from email.message import EmailMessage
from email.utils import formataddr

# ── SUPABASE ─────────────────────────────────────────────────────────────────
url           = st.secrets["connections"]["supabase"]["SUPABASE_URL"]
key           = st.secrets["connections"]["supabase"]["SUPABASE_KEY"]
service_key   = st.secrets["connections"]["supabase"]["SUPABASE_SERVICE_KEY"]
supabase:       Client = create_client(url, key)
supabase_admin: Client = create_client(url, service_key)

# ── COSTANTI SESSIONE ─────────────────────────────────────────────────────────
SECRET_KEY  = os.environ.get("SESSION_SECRET", "chiave_di_fallback_solo_locale")
COOKIE_NAME = "web_session"
TIMEOUT_SEC = 5 * 60
ADMIN_EMAIL = st.secrets.get("ADMIN_EMAIL") or os.environ.get("ADMIN_EMAIL", "")

cookie = CookieController()

defaults = {
    "autenticato": False,
    "step_verifica": False,
    "email_in_verifica": "",
    "username": "",
    "session_token": "",
    "pagina_account": False,
    "avatar_url": "",
}


# ══════════════════════════════════════════════════════════════════════════════
#  GESTIONE TOKEN HMAC
# ══════════════════════════════════════════════════════════════════════════════

def genera_token(email: str, username: str) -> str:
    ts      = str(int(time.time()))
    payload = f"{email}|{username}|{ts}"
    firma   = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return base64.urlsafe_b64encode(f"{payload}|{firma}".encode()).decode()


def verifica_token(token: str) -> dict | None:
    try:
        raw   = base64.urlsafe_b64decode(token.encode()).decode()
        parti = raw.split("|")
        if len(parti) != 4:
            return None
        email, username, ts, firma_ricevuta = parti
        payload  = f"{email}|{username}|{ts}"
        firma_ok = hmac.new(SECRET_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(firma_ok, firma_ricevuta):
            return None
        return {"email": email, "username": username, "ts": int(ts)}
    except Exception:
        return None


def token_scaduto(ts: int, email: str = None) -> bool:
    # Admin never times out
    if email and email == ADMIN_EMAIL:
        return False
    return (time.time() - ts) > TIMEOUT_SEC


def aggiorna_token(email: str, username: str) -> str:
    nuovo = genera_token(email, username)
    cookie.set(COOKIE_NAME, nuovo)
    st.session_state.session_token = nuovo
    return nuovo


def controlla_sessione():
    if st.session_state.autenticato:
        aggiorna_token(st.session_state.email_in_verifica, st.session_state.username)
        return

    token = cookie.get(COOKIE_NAME)
    if not token:
        return

    dati = verifica_token(token)
    if not dati:
        cookie.remove(COOKIE_NAME)
        return

    if token_scaduto(dati["ts"], dati["email"]):
        cookie.remove(COOKIE_NAME)
        st.warning("⏱️ Sessione scaduta per inattività. Effettua nuovamente il login.")
        return

    st.session_state.autenticato       = True
    st.session_state.email_in_verifica = dati["email"]
    st.session_state.username          = dati["username"]
    st.session_state.session_token     = token
    st.session_state.avatar_url        = carica_avatar(dati["email"]) or ""
    aggiorna_token(dati["email"], dati["username"])


def do_logout():
    cookie.remove(COOKIE_NAME)
    for k, v in defaults.items():
        st.session_state[k] = v
    st.session_state.pagina = "dashboard"
    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  REGISTRAZIONE E LOGIN
# ══════════════════════════════════════════════════════════════════════════════

def registra_utente_pendente(email, password):
    res    = supabase_admin.table("utenti").select("*").eq("email", email).execute()
    utenti = res.data

    if utenti:
        if utenti[0].get("stato") == "active":
            return False, "Questa email è già registrata!\nControlla lo spam se non trovi il codice."

    codice        = str(secrets.randbelow(900000) + 100000)
    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    dati = {
        "email":           email,
        "password_hash":   password_hash,
        "stato":           "pending",
        "codice_conferma": codice,
    }

    try:
        supabase_admin.table("utenti").upsert(dati, on_conflict="email").execute()

        email_mittente    = st.secrets["email"]["EMAIL_MITTENTE"]
        password_mittente = st.secrets["email"]["EMAIL_PASSWORD"]
        smtp_server       = st.secrets["email"]["SMTP_SERVER"]
        smtp_port         = st.secrets["email"]["SMTP_PORT"]

        msg            = EmailMessage()
        msg["Subject"] = "Il tuo Codice di Verifica"
        msg["From"]    = formataddr(("Amami.net", email_mittente))
        msg["To"]      = email

        html_template = f"""
        <html>
        <body style="margin:0;padding:0;font-family:'Segoe UI',Tahoma,Geneva,Verdana,sans-serif;background-color:#f4f4f4;">
            <table width="100%" border="0" cellspacing="0" cellpadding="0" style="background-color:#f4f4f4;padding:40px 0;">
                <tr><td align="center">
                    <table width="400" border="0" cellspacing="0" cellpadding="0"
                           style="background-color:#ffffff;padding:40px;border-radius:8px;box-shadow:0 4px 10px rgba(0,0,0,0.1);">
                        <tr><td align="left" style="color:#333333;font-size:24px;font-weight:bold;padding-bottom:20px;">
                            Conferma il tuo account</td></tr>
                        <tr><td align="left" style="color:#666666;font-size:16px;line-height:1.5;padding-bottom:30px;">
                            Grazie per esserti registrato su <b>Amami</b>. Inserisci il seguente codice:</td></tr>
                        <tr><td align="center"
                                style="background-color:#f0f2f5;padding:20px;border-radius:4px;
                                       font-size:32px;font-weight:bold;letter-spacing:5px;color:#1c1e21;">
                            {codice}</td></tr>
                        <tr><td align="left"
                                style="padding-top:40px;border-top:1px solid #eeeeee;
                                       color:#333333;font-size:14px;font-weight:bold;">
                            Grazie,<br>Team Amami</td></tr>
                    </table>
                </td></tr>
            </table>
        </body>
        </html>
        """
        msg.add_alternative(html_template, subtype="html")

        with smtplib.SMTP_SSL(smtp_server, smtp_port) as smtp:
            smtp.login(email_mittente, password_mittente)
            smtp.send_message(msg)

        return True, "Codice inviato correttamente!"

    except Exception as e:
        return False, f"Errore durante la registrazione: {str(e)}"


def conferma_codice(email, codice_inserito):
    res = supabase_admin.table("utenti").select("*").eq("email", email).execute()
    if res.data:
        utente = res.data[0]
        if str(utente.get("codice_conferma")) == str(codice_inserito):
            supabase_admin.table("utenti").update({
                "stato": "active",
                "codice_conferma": None,
            }).eq("email", email).execute()
            return True
    return False


def verifica_login(email, password):
    res = supabase_admin.table("utenti").select("*").eq("email", email).eq("stato", "active").execute()
    if res.data:
        utente = res.data[0]
        if bcrypt.checkpw(password.encode("utf-8"), utente["password_hash"].encode("utf-8")):
            return True, utente.get("username")
    return False, None


# ══════════════════════════════════════════════════════════════════════════════
#  GESTIONE ACCOUNT
# ══════════════════════════════════════════════════════════════════════════════

def aggiorna_username(email: str, nuovo_username: str) -> tuple[bool, str]:
    try:
        supabase_admin.table("utenti").update({"username": nuovo_username}).eq("email", email).execute()
        return True, "Nickname aggiornato."
    except Exception as e:
        return False, f"Errore: {str(e)}"


def cambia_password(email: str, password_attuale: str, nuova_password: str) -> tuple[bool, str]:
    try:
        res = supabase_admin.table("utenti").select("*").eq("email", email).eq("stato", "active").execute()
        if not res.data:
            return False, "Account non trovato."
        utente = res.data[0]
        if not bcrypt.checkpw(password_attuale.encode("utf-8"), utente["password_hash"].encode("utf-8")):
            return False, "La password attuale non è corretta."
        nuovo_hash = bcrypt.hashpw(nuova_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        supabase_admin.table("utenti").update({"password_hash": nuovo_hash}).eq("email", email).execute()
        return True, "Password aggiornata con successo."
    except Exception as e:
        return False, f"Errore durante il cambio password: {str(e)}"


def elimina_account(email: str, password: str) -> tuple[bool, str]:
    try:
        res = supabase_admin.table("utenti").select("*").eq("email", email).execute()
        if not res.data:
            return False, "Account non trovato."
        utente = res.data[0]
        if not bcrypt.checkpw(password.encode("utf-8"), utente["password_hash"].encode("utf-8")):
            return False, "Password non corretta. Impossibile eliminare l'account."
        supabase_admin.table("utenti").delete().eq("email", email).execute()
        return True, "Account eliminato definitivamente."
    except Exception as e:
        return False, f"Errore durante l'eliminazione: {str(e)}"


def aggiorna_avatar(email: str, file_bytes: bytes, estensione: str) -> tuple[bool, str]:
    try:
        path = f"{email}/avatar.{estensione}"
        supabase_admin.storage.from_("avatars").upload(
            path, file_bytes, {"content-type": f"image/{estensione}", "upsert": "true"}
        )
        url = supabase_admin.storage.from_("avatars").get_public_url(path)
        supabase_admin.table("utenti").update({"avatar_url": url}).eq("email", email).execute()
        return True, url
    except Exception as e:
        return False, str(e)


def carica_avatar(email: str) -> str | None:
    try:
        res = supabase_admin.table("utenti").select("avatar_url").eq("email", email).execute()
        if res.data:
            return res.data[0].get("avatar_url")
        return None
    except Exception:
        return None