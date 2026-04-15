import streamlit as st
from utils.auth import aggiorna_token, do_logout, cambia_password, elimina_account, aggiorna_username, aggiorna_avatar
from components.forms import mostra_barra_password
from utils.validators import analizza_password


def mostra_account():
    st.title("\u2699\ufe0f Il mio Account")
    st.caption(f"Loggato come: {st.session_state.email_in_verifica}")

    with st.expander("\U0001f5bc\ufe0f Foto Profilo", expanded=True):
        avatar_attuale = st.session_state.get("avatar_url", "")
        if avatar_attuale:
            st.image(avatar_attuale, width=100, caption="Foto attuale")
        file_img = st.file_uploader(
            "Carica nuova foto profilo",
            type=["jpg", "jpeg", "png", "webp"],
            key="upload_avatar",
        )
        if file_img:
            st.image(file_img, width=100, caption="Anteprima")
            if st.button("\U0001f4be Salva Foto Profilo"):
                estensione = file_img.name.split(".")[-1].lower()
                if estensione == "jpg":
                    estensione = "jpeg"
                ok, risultato = aggiorna_avatar(
                    st.session_state.email_in_verifica,
                    file_img.read(),
                    estensione,
                )
                if ok:
                    st.session_state.avatar_url = risultato
                    st.success("\u2705 Foto profilo aggiornata!")
                    st.rerun()
                else:
                    st.error(f"\u274c {risultato}")

    with st.expander("\U0001f464 Modifica Nickname"):
        with st.form("form_nickname"):
            nuovo_nick = st.text_input(
                "Nuovo nickname",
                value=st.session_state.username,
                max_chars=30,
                placeholder="Il tuo nome visualizzato",
            )
            btn_nick = st.form_submit_button("\U0001f4be Salva Nickname")
            if btn_nick:
                if not nuovo_nick.strip():
                    st.error("Il nickname non puo' essere vuoto.")
                elif nuovo_nick.strip() == st.session_state.username:
                    st.info("Il nickname e' gia' quello impostato.")
                else:
                    ok, msg = aggiorna_username(st.session_state.email_in_verifica, nuovo_nick.strip())
                    if ok:
                        st.session_state.username = nuovo_nick.strip()
                        aggiorna_token(st.session_state.email_in_verifica, st.session_state.username)
                        st.success(f"\u2705 Nickname aggiornato in **{st.session_state.username}**")
                    else:
                        st.error(msg)

    with st.expander("\U0001f4e7 La tua Email"):
        st.info(
            f"La tua email attuale è: **{st.session_state.email_in_verifica}**\n\n"
            "Per modificare l'email contatta il supporto oppure elimina l'account e registrati nuovamente."
        )

    with st.expander("\U0001f511 Cambia Password"):
        with st.form("form_password"):
            pass_attuale  = st.text_input("Password attuale", type="password")
            nuova_pass    = st.text_input("Nuova password", type="password", help="Min. 8 caratteri, 1 numero, 1 simbolo")
            conferma_pass = st.text_input("Conferma nuova password", type="password")
            if nuova_pass:
                mostra_barra_password(nuova_pass)
            btn_pass = st.form_submit_button("\U0001f512 Aggiorna Password")
            if btn_pass:
                if not pass_attuale or not nuova_pass or not conferma_pass:
                    st.error("Compila tutti i campi.")
                elif nuova_pass != conferma_pass:
                    st.error("Le due password non coincidono.")
                else:
                    info = analizza_password(nuova_pass)
                    if not info["valida"]:
                        st.error(f"Password non valida: {', '.join(info['requisiti_mancanti'])}.")
                    else:
                        successo, msg = cambia_password(st.session_state.email_in_verifica, pass_attuale, nuova_pass)
                        if successo:
                            st.success("\u2705 Password aggiornata con successo!")
                        else:
                            st.error(f"\u274c {msg}")

    with st.expander("\U0001f6aa Logout"):
        st.write("Disconnettiti dalla sessione corrente.")
        if st.button("Esci ora", type="primary", use_container_width=True):
            do_logout()

    with st.expander("\U0001f5d1\ufe0f Elimina Account"):
        st.error(
            "\u26a0\ufe0f **Attenzione**: questa operazione è irreversibile. "
            "Tutti i tuoi dati verranno eliminati permanentemente."
        )
        with st.form("form_elimina"):
            conferma_email = st.text_input("Digita la tua email per confermare", placeholder="tu@esempio.com")
            pass_elimina   = st.text_input("Inserisci la tua password", type="password")
            conferma_check = st.checkbox("Confermo di voler eliminare definitivamente il mio account")
            btn_elimina    = st.form_submit_button("\U0001f5d1\ufe0f Elimina Account", type="primary")
            if btn_elimina:
                if not conferma_check:
                    st.error("Devi spuntare la casella di conferma.")
                elif conferma_email.strip() != st.session_state.email_in_verifica:
                    st.error("L'email inserita non corrisponde al tuo account.")
                else:
                    successo, msg = elimina_account(st.session_state.email_in_verifica, pass_elimina)
                    if successo:
                        st.success("Account eliminato. Arrivederci!")
                        do_logout()
                    else:
                        st.error(f"\u274c {msg}")
