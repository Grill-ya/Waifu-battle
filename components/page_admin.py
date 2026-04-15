import streamlit as st
from utils.waifu_db import (
    is_admin,
    crea_waifu,
    elimina_waifu,
    aggiorna_waifu,
    carica_tutte_waifus,
    crea_torneo,
    elimina_torneo,
    avvia_torneo,
    carica_torneo_by_id,
    carica_tutti_tornei,
    carica_torneo_attivo,
    carica_battaglia_attiva,
    carica_waifu_by_id,
    carica_voti_battaglia,
    chiudi_battaglia_e_avvia_prossima,
    carica_battaglie_torneo,
    avanza_torneo_se_necessario,
)


def mostra_admin():
    if not is_admin(st.session_state.email_in_verifica):
        st.error("🚫 Accesso negato. Solo gli admin possono accedere a questa sezione.")
        return
    
    st.title("⚙️ Admin Panel - Waifu Battle")
    
    tab_waifus, tab_torneo, tab_battaglia = st.tabs(["📝 Gestione Waifus", "🏆 Gestione Torneo", "⚔️ Battaglia in Corso"])
    
    # ── TAB: WAIFUS ──────────────────────────────────────────────────────────
    with tab_waifus:
        st.subheader("Crea Nuova Waifu")
        
        with st.form("form_crea_waifu"):
            col1, col2 = st.columns(2)
            
            with col1:
                nome = st.text_input("Nome *", placeholder="Es. Asuna Yuuki")
                serie = st.text_input("Serie *", placeholder="Es. Sword Art Online")
                altezza = st.text_input("Altezza", placeholder="Es. 165 cm")
                peso = st.text_input("Peso", placeholder="Es. 55 kg")
                misure = st.text_input("Misure", placeholder="Es. 85-60-87")
            
            with col2:
                doppiatrice = st.text_input("Doppiatrice", placeholder="Es. Haruka Tomatsu")
                personalita = st.text_area("Personalità", placeholder="Descrivi la personalità...")
                curiosita = st.text_area("Curiosità", placeholder="Fatti interessanti...")
                birthday = st.text_input("Birthday", placeholder="Es. 7 Ottobre")
            
            immagine = st.file_uploader("Immagine *", type=["jpg", "jpeg", "png", "webp"])
            
            btn_crea = st.form_submit_button("✅ Crea Waifu", use_container_width=True)
            
            if btn_crea:
                if not nome or not serie or not immagine:
                    st.error("Compila almeno Nome, Serie e Immagine")
                else:
                    estensione = immagine.name.split(".")[-1].lower()
                    if estensione == "jpg":
                        estensione = "jpeg"
                    
                    ok, msg = crea_waifu(
                        nome, serie, altezza or "N/A", peso or "N/A", misure or "N/A",
                        doppiatrice or "N/A", personalita or "N/A", curiosita or "N/A",
                        birthday or "N/A", immagine.read(), estensione
                    )
                    
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
        
        st.divider()
        st.subheader("Waifus Registrate")
        
        waifus = carica_tutte_waifus()
        if waifus:
            for w in waifus:
                with st.expander(f"{w['nome']} - {w['serie']}"):
                    col_img, col_info = st.columns([1, 2])
                    with col_img:
                        st.image(w["immagine_url"], width=150)
                    with col_info:
                        st.markdown(f"**ID:** {w['id']}")
                        st.markdown(f"**Altezza:** {w['altezza']}")
                        st.markdown(f"**Peso:** {w['peso']}")
                        st.markdown(f"**Misure:** {w['misure']}")
                        st.markdown(f"**Doppiatrice:** {w['doppiatrice']}")
                        st.markdown(f"**Birthday:** {w.get('birthday', 'N/A')}")
                        st.divider()
                        col_btn_edit, col_btn_del = st.columns(2)
                        with col_btn_edit:
                            if st.button("✏️ Modifica", key=f"edit_{w['id']}"):
                                st.session_state[f"editing_{w['id']}"] = True
                                st.session_state.pop(f"confirm_del_{w['id']}", None)
                        with col_btn_del:
                            if st.button("🗑️ Elimina", key=f"del_{w['id']}", type="primary"):
                                st.session_state[f"confirm_del_{w['id']}"] = True
                                st.session_state.pop(f"editing_{w['id']}", None)

                        # ── EDIT FORM ────────────────────────────────────────
                        if st.session_state.get(f"editing_{w['id']}"):
                            st.divider()
                            with st.form(key=f"form_edit_{w['id']}"):
                                st.markdown("**Modifica dati waifu**")
                                ec1, ec2 = st.columns(2)
                                with ec1:
                                    e_nome       = st.text_input("Nome",       value=w["nome"])
                                    e_serie      = st.text_input("Serie",      value=w["serie"])
                                    e_altezza    = st.text_input("Altezza",    value=w["altezza"])
                                    e_peso       = st.text_input("Peso",       value=w["peso"])
                                    e_misure     = st.text_input("Misure",     value=w["misure"])
                                with ec2:
                                    e_doppiatrice = st.text_input("Doppiatrice", value=w["doppiatrice"])
                                    e_birthday    = st.text_input("Birthday",    value=w.get("birthday", ""))
                                    e_personalita = st.text_area("Personalità",  value=w["personalita"], height=100)
                                    e_curiosita   = st.text_area("Curiosità",    value=w["curiosita"],   height=100)
                                e_immagine = st.file_uploader("Nuova immagine (opzionale)", type=["jpg", "jpeg", "png", "webp"], key=f"img_{w['id']}")
                                
                                fc1, fc2 = st.columns(2)
                                with fc1:
                                    btn_salva   = st.form_submit_button("💾 Salva", use_container_width=True)
                                with fc2:
                                    btn_annulla = st.form_submit_button("❌ Annulla", use_container_width=True)

                                if btn_salva:
                                    dati_aggiornati = {
                                        "nome": e_nome, "serie": e_serie, "altezza": e_altezza,
                                        "peso": e_peso, "misure": e_misure, "doppiatrice": e_doppiatrice,
                                        "personalita": e_personalita, "curiosita": e_curiosita,
                                        "birthday": e_birthday,
                                    }
                                    img_bytes, estensione = None, None
                                    if e_immagine:
                                        estensione = e_immagine.name.split(".")[-1].lower()
                                        if estensione == "jpg":
                                            estensione = "jpeg"
                                        img_bytes = e_immagine.read()
                                    ok, msg = aggiorna_waifu(w["id"], dati_aggiornati, img_bytes, estensione, e_nome)
                                    if ok:
                                        st.success(msg)
                                        st.session_state.pop(f"editing_{w['id']}", None)
                                        st.rerun()
                                    else:
                                        st.error(msg)
                                if btn_annulla:
                                    st.session_state.pop(f"editing_{w['id']}", None)
                                    st.rerun()

                        # ── DELETE CONFIRM ───────────────────────────────────
                        if st.session_state.get(f"confirm_del_{w['id']}"):
                            st.warning(f"Sei sicuro di voler eliminare **{w['nome']}**?")
                            col_yes, col_no = st.columns(2)
                            with col_yes:
                                if st.button("✅ Sì, elimina", key=f"yes_{w['id']}"):
                                    ok, msg = elimina_waifu(w['id'], w.get('immagine_url', ''))
                                    if ok:
                                        st.success(msg)
                                        st.session_state.pop(f"confirm_del_{w['id']}", None)
                                        st.rerun()
                                    else:
                                        st.error(msg)
                            with col_no:
                                if st.button("❌ Annulla", key=f"no_{w['id']}"):
                                    st.session_state.pop(f"confirm_del_{w['id']}", None)
                                    st.rerun()
        else:
            st.info("Nessuna waifu registrata ancora")
    
    # ── TAB: TORNEO ──────────────────────────────────────────────────────────
    with tab_torneo:
        st.subheader("Crea Nuovo Torneo")
        
        waifus = carica_tutte_waifus()
        
        if not waifus:
            st.warning("Devi prima creare delle waifus nella tab 'Gestione Waifus'")
            return
        
        with st.form("form_crea_torneo"):
            nome_torneo = st.text_input("Nome Torneo", placeholder="Es. Waifu Battle 2026")
            
            st.markdown("**Seleziona le waifus partecipanti (8, 12 o 16):**")
            
            waifu_selezionate = []
            for w in waifus:
                if st.checkbox(f"{w['nome']} ({w['serie']})", key=f"waifu_{w['id']}"):
                    waifu_selezionate.append(w['id'])
            
            btn_crea_torneo = st.form_submit_button("🏆 Crea Torneo", use_container_width=True)
            
            if btn_crea_torneo:
                if not nome_torneo:
                    st.error("Inserisci un nome per il torneo")
                elif len(waifu_selezionate) not in [8, 12, 16]:
                    st.error(f"Devi selezionare 8, 12 o 16 waifus (selezionate: {len(waifu_selezionate)})")
                else:
                    ok, msg = crea_torneo(nome_torneo, waifu_selezionate)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
        
        st.divider()
        st.subheader("Avvia Torneo")
        
        stati_emoji = {"setup": "⏳ Setup", "active": "⚔️ Attivo", "completed": "🏆 Completato"}
        tutti_tornei = carica_tutti_tornei()

        if not tutti_tornei:
            st.info("Nessun torneo creato ancora.")
        else:
            for t in tutti_tornei:
                stato_label = stati_emoji.get(t["stato"], t["stato"])
                with st.expander(f"#{t['id']} — {t['nome']}  |  {stato_label}  |  {len(t['waifu_ids'])} waifus"):
                    st.markdown(f"**ID:** {t['id']}")
                    st.markdown(f"**Stato:** {stato_label}")
                    st.markdown(f"**Round corrente:** {t['round_corrente']}")
                    if t["stato"] == "setup":
                        if st.button("🚀 Avvia", key=f"avvia_{t['id']}", use_container_width=True):
                            ok, msg = avvia_torneo(t["id"])
                            if ok:
                                st.success(msg)
                                st.balloons()
                                st.rerun()
                            else:
                                st.error(msg)
                    else:
                        st.info(f"Torneo non avviabile — stato attuale: {t['stato']}")
                    
                    st.divider()
                    if st.button("🗑️ Elimina Torneo", key=f"del_t_{t['id']}", type="primary"):
                        st.session_state[f"confirm_del_t_{t['id']}"] = True
                    if st.session_state.get(f"confirm_del_t_{t['id']}"):
                        st.warning(f"Eliminare **{t['nome']}** e tutte le sue battaglie?")
                        c1, c2 = st.columns(2)
                        with c1:
                            if st.button("✅ Sì, elimina", key=f"yes_t_{t['id']}"):
                                ok, msg = elimina_torneo(t["id"])
                                if ok:
                                    st.success(msg)
                                    st.session_state.pop(f"confirm_del_t_{t['id']}", None)
                                    st.rerun()
                                else:
                                    st.error(msg)
                        with c2:
                            if st.button("❌ Annulla", key=f"no_t_{t['id']}"):
                                st.session_state.pop(f"confirm_del_t_{t['id']}", None)
                                st.rerun()

    # ── TAB: BATTAGLIA IN CORSO ───────────────────────────────────────────────
    with tab_battaglia:
        st.subheader("Battaglia in Corso")

        from datetime import datetime
        from utils.waifu_db import carica_battaglie_torneo

        battaglia = carica_battaglia_attiva()
        torneo_attivo = carica_torneo_attivo() or (carica_tutti_tornei() or [None])[0]

        # Run and show debug
        debug_msg = avanza_torneo_se_necessario()
        # Extra detail: show all battles grouped by round
        torneo_d = carica_torneo_attivo() or (carica_tutti_tornei() or [None])[0]
        if torneo_d:
            tutte_b = carica_battaglie_torneo(torneo_d["id"])
            rounds_detail = {}
            for b in tutte_b:
                r = b["round"]
                rounds_detail.setdefault(r, []).append(f"id={b['id']} stato={b['stato']} v={b.get('vincitore_id','?')}")
        with st.expander("🔍 Debug stato torneo"):
            st.code(debug_msg)
            if torneo_d:
                st.markdown(f"**waifu_ids ({len(torneo_d['waifu_ids'])}):** {torneo_d['waifu_ids']}")
                for r in sorted(rounds_detail):
                    st.markdown(f"**Round {r}** ({len(rounds_detail[r])} battaglie):")
                    for line in rounds_detail[r]:
                        st.text(line)

        if not battaglia:
            st.warning("Nessuna battaglia attiva al momento.")

            # Show all battles to diagnose
            if torneo_attivo:
                st.markdown(f"**Torneo:** {torneo_attivo['nome']} — Round corrente: {torneo_attivo['round_corrente']}")
                tutte = carica_battaglie_torneo(torneo_attivo["id"])
                if tutte:
                    st.markdown("**Tutte le battaglie nel torneo:**")
                    for b in tutte:
                        w1 = carica_waifu_by_id(b["waifu1_id"])
                        w2 = carica_waifu_by_id(b["waifu2_id"])
                        n1 = w1["nome"] if w1 else b["waifu1_id"]
                        n2 = w2["nome"] if w2 else b["waifu2_id"]
                        vincitore = ""
                        if b.get("vincitore_id"):
                            wv = carica_waifu_by_id(b["vincitore_id"])
                            vincitore = f" → 🏆 {wv['nome']}" if wv else ""
                        st.markdown(f"- Round {b['round']} | **{n1}** vs **{n2}** | `{b['stato']}`{vincitore}")

                    # Check if we can manually trigger next battle
                    completed = [b for b in tutte if b["stato"] == "completed"]
                    active    = [b for b in tutte if b["stato"] == "active"]
                    if not active:
                        st.divider()
                        st.info("Non c'è nessuna battaglia attiva. Puoi avviare manualmente il prossimo scontro.")
                        if st.button("▶️ Avvia Prossimo Scontro", use_container_width=True):
                            if completed:
                                last = sorted(completed, key=lambda x: x["id"])[-1]
                                ok, msg = chiudi_battaglia_e_avvia_prossima(last["id"])
                                # chiudi_battaglia_e_avvia_prossima re-closes already closed battle
                                # so we need a dedicated trigger — just call the next-battle logic directly
                                st.info(msg)
                                st.rerun()
                else:
                    st.info("Nessuna battaglia trovata per questo torneo.")
        else:
            waifu1 = carica_waifu_by_id(battaglia["waifu1_id"])
            waifu2 = carica_waifu_by_id(battaglia["waifu2_id"])
            voti   = carica_voti_battaglia(battaglia["id"])
            v1     = voti.get(battaglia["waifu1_id"], 0)
            v2     = voti.get(battaglia["waifu2_id"], 0)
            totale = v1 + v2

            ora_fine        = datetime.fromisoformat(battaglia["ora_fine"].replace("Z", "+00:00"))
            tempo_rimanente = ora_fine - datetime.utcnow()
            ore    = max(0, int(tempo_rimanente.total_seconds() // 3600))
            minuti = max(0, int((tempo_rimanente.total_seconds() % 3600) // 60))

            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**{waifu1['nome'] if waifu1 else '?'}**")
                st.metric("Voti", v1)
            with col2:
                st.markdown(f"**{waifu2['nome'] if waifu2 else '?'}**")
                st.metric("Voti", v2)

            st.markdown(f"**Totale voti:** {totale}  |  **Tempo rimanente:** {ore}h {minuti}m")
            st.markdown(f"**ID Battaglia:** {battaglia['id']}  |  **Round:** {battaglia['round']}")
