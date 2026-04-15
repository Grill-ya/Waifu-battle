import streamlit as st
from dotenv import load_dotenv
from utils.auth import (
    controlla_sessione,
    genera_token,
    defaults,
    COOKIE_NAME,
    cookie,
    registra_utente_pendente,
    conferma_codice,
    verifica_login,
    carica_avatar,
)
from utils.validators import email_valida, analizza_password
from components.forms import mostra_barra_password

load_dotenv()

st.set_page_config(
    page_title="Amami.net",
    page_icon="\U0001f510",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Always injected first — hides sidebar before any content renders
st.markdown("""
    <style>
    [data-testid="stHeaderActionElements"] { display: none !important; }
    [data-testid="stSidebar"]              { display: none !important; }
    [data-testid="collapsedControl"]       { display: none !important; }
    .stDeployButton                        { display: none !important; }
    [data-testid="stToolbarActionButtonIcon"] { display: none !important; }
    </style>
""", unsafe_allow_html=True)

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if "pagina" not in st.session_state:
    st.session_state.pagina = "dashboard"

controlla_sessione()


def mostra_login():
    st.title("\U0001f510 Accesso Area Protetta")

    if st.session_state.step_verifica:
        st.warning(f"\U0001f4e7 Abbiamo inviato un codice a: **{st.session_state.email_in_verifica}**")
        with st.form("verify_form"):
            codice       = st.text_input("Inserisci il codice di 6 cifre", max_chars=6, placeholder="123456")
            btn_conferma = st.form_submit_button("\u2705 Attiva Account")
            if btn_conferma:
                if not codice.strip().isdigit() or len(codice.strip()) != 6:
                    st.error("Il codice deve essere di esattamente 6 cifre numeriche.")
                elif conferma_codice(st.session_state.email_in_verifica, codice.strip()):
                    st.success("\u2705 Account attivato! Ora puoi effettuare il login.")
                    st.session_state.step_verifica = False
                else:
                    st.error("\u274c Codice errato o scaduto. Riprova.")
        if st.button("\u2190 Torna al login"):
            st.session_state.step_verifica = False
            st.rerun()
        return

    tab_login, tab_reg = st.tabs(["\U0001f511 Accedi", "\U0001f4dd Crea Account"])

    with tab_login:
        with st.form("login_form"):
            email_log = st.text_input("Email", placeholder="tu@esempio.com")
            pass_log  = st.text_input("Password", type="password")
            btn_login = st.form_submit_button("Entra")
            if btn_login:
                if not email_log or not pass_log:
                    st.warning("Compila tutti i campi.")
                elif not email_valida(email_log):
                    st.error("Formato email non valido.")
                else:
                    ok, username_db = verifica_login(email_log.strip(), pass_log)
                    if ok:
                        username = username_db or email_log.split("@")[0].capitalize()
                        token    = genera_token(email_log.strip(), username)
                        st.session_state.autenticato       = True
                        st.session_state.email_in_verifica = email_log.strip()
                        st.session_state.username          = username
                        st.session_state.session_token     = token
                        st.session_state.avatar_url        = carica_avatar(email_log.strip()) or ""
                        st.session_state.pagina            = "dashboard"
                        cookie.set(COOKIE_NAME, token)
                        st.rerun()
                    else:
                        st.error("Credenziali errate o account non ancora attivato.")

    with tab_reg:
        with st.form("reg_form"):
            st.subheader("Registrati ora")
            nuova_email = st.text_input("Email", placeholder="tu@esempio.com")
            nuova_pass  = st.text_input("Password", type="password", help="Min. 8 caratteri, 1 numero, 1 simbolo")
            if nuova_pass:
                mostra_barra_password(nuova_pass)
            with st.expander("\U0001f4c4 Consulta Informativa Privacy"):
                st.markdown("""
                    **Informativa Privacy (Amami.net)** - Ai sensi del GDPR (Regolamento UE 2016/679):
                    - **Dati raccolti**: Solo il tuo indirizzo email.
                    - **Finalita'**: Creazione dell'account e sicurezza.
                    - **Diritti**: Puoi eliminare il tuo account in qualsiasi momento.
                """)
            accetto_privacy = st.checkbox("Ho letto e accetto l'informativa sulla privacy")
            btn_reg = st.form_submit_button("Invia Codice di Verifica")
            if btn_reg:
                if not accetto_privacy:
                    st.error("Devi accettare l'informativa sulla privacy per continuare.")
                elif not nuova_email or not nuova_pass:
                    st.warning("Per favore, compila tutti i campi.")
                elif not email_valida(nuova_email):
                    st.error("Formato email non valido (es. nome@dominio.it).")
                else:
                    info = analizza_password(nuova_pass)
                    if not info["valida"]:
                        st.error(f"Password non valida: {', '.join(info['requisiti_mancanti'])}.")
                    else:
                        successo, msg = registra_utente_pendente(nuova_email.strip(), nuova_pass)
                        if successo:
                            st.session_state.step_verifica     = True
                            st.session_state.email_in_verifica = nuova_email.strip()
                            st.rerun()
                        else:
                            st.markdown(
                                f"<div style='text-align:center;color:#ff4b4b;'>{msg}</div>",
                                unsafe_allow_html=True,
                            )

    st.info("\U0001f4a1 Solo gli utenti registrati e verificati possono accedere al sito.")


def mostra_app():
    # Show sidebar only for authenticated pages
    st.markdown("""
        <style>
        [data-testid="stSidebar"]        { display: flex !important; }
        [data-testid="collapsedControl"] { display: flex !important; }
        </style>
    """, unsafe_allow_html=True)

    from components.sidebar import mostra_sidebar
    from components.page_dashboard import mostra_dashboard
    from components.page_account import mostra_account
    from components.page_admin import mostra_admin

    mostra_sidebar()

    if st.session_state.pagina == "dashboard":
        mostra_dashboard()
    elif st.session_state.pagina == "account":
        mostra_account()
    elif st.session_state.pagina == "admin":
        mostra_admin()


# ── Router ────────────────────────────────────────────────────────────────────
if st.session_state.autenticato:
    mostra_app()
else:
    mostra_login()
