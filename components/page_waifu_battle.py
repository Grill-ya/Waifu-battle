import streamlit as st
from datetime import datetime
import base64
import os
from utils.waifu_db import (
    carica_battaglia_attiva,
    carica_waifu_by_id,
    vota_battaglia,
    carica_voti_battaglia,
    carica_voto_utente,
    chiudi_battaglia_e_avvia_prossima,
    avanza_torneo_se_necessario,
    carica_torneo_attivo,
    carica_tutti_tornei,
    carica_battaglie_torneo,
)
from utils.auth import ADMIN_EMAIL

def _bg_base64() -> str:
    """Load vs_background.jpg as base64, return empty string if not found."""
    path = os.path.join(os.path.dirname(__file__), "..", "static", "vs_background.jpg")
    try:
        with open(os.path.normpath(path), "rb") as f:
            return base64.b64encode(f.read()).decode()
    except FileNotFoundError:
        return ""

IMG_STYLE = """
<style>
.block-container {
    padding-top: 1rem !important;
}
.battle-arena {
    position: relative;
    width: 100%;
    border-radius: 16px;
    overflow: hidden;
    background: #000;
}
.battle-bg {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    opacity: 0.85;
    z-index: 0;
}
.battle-fighters {
    position: relative;
    z-index: 1;
    display: flex;
    gap: 0;
    height: 420px;
}
.fighter-box {
    flex: 1;
    height: 420px;
    overflow: hidden;
    display: flex;
    align-items: flex-start;
    justify-content: center;
}
.fighter-box img {
    height: 420px;
    width: 100%;
    object-fit: contain;
    object-position: top center;
}
.fighter-left img  { border-radius: 16px 0 0 16px; }
.fighter-right img { border-radius: 0 16px 16px 0; }

/* voted button: default bg, soft green border */
div[data-testid="stButton"]:has(button[kind="primary"]) button {
    background-color: transparent !important;
    color: inherit !important;
    border: 2px solid #6aab6a !important;
    box-shadow: 0 0 6px rgba(106, 171, 106, 0.35) !important;
}
div[data-testid="stButton"]:has(button[kind="primary"]) button:hover {
    border-color: #7fc47f !important;
    box-shadow: 0 0 10px rgba(106, 171, 106, 0.5) !important;
}
</style>
"""


def mostra_waifu_battle():
    st.markdown(IMG_STYLE, unsafe_allow_html=True)
    st.markdown("<h1 style='text-align:center;margin-bottom:0'>Waifu Battle</h1>", unsafe_allow_html=True)

    # Admin-only: terminate current battle early
    if st.session_state.get("email_in_verifica") == ADMIN_EMAIL:
        battaglia_check = carica_battaglia_attiva()
        if battaglia_check:
            if st.button("⏹️ Termina Battaglia Ora", type="primary"):
                ok, msg = chiudi_battaglia_e_avvia_prossima(battaglia_check["id"])
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    # Advance tournament automatically on every page load
    avanza_torneo_se_necessario()

    battaglia = carica_battaglia_attiva()

    # Check if there's a completed tournament with a winner
    torneo_check = carica_torneo_attivo()
    if not torneo_check:
        tornei_all = carica_tutti_tornei()
        torneo_check = tornei_all[0] if tornei_all else None
    torneo_completato = torneo_check and torneo_check.get("stato") == "completed"

    if not battaglia and not torneo_completato:
        st.info("🕐 Nessuna battaglia attiva al momento. Torna più tardi!")

    if battaglia:
        waifu1 = carica_waifu_by_id(battaglia["waifu1_id"])
        waifu2 = carica_waifu_by_id(battaglia["waifu2_id"])

        if not waifu1 or not waifu2:
            st.error("Errore nel caricamento delle waifus")
        else:
            ora_fine = datetime.fromisoformat(battaglia["ora_fine"].replace("Z", "+00:00"))
            tempo_rimanente = ora_fine - datetime.utcnow()

            # Auto-close if timer expired
            if tempo_rimanente.total_seconds() <= 0:
                ok, msg = chiudi_battaglia_e_avvia_prossima(battaglia["id"])
                if ok:
                    st.rerun()
                else:
                    st.error(f"Errore chiusura automatica: {msg}")
            else:
                ore    = int(tempo_rimanente.total_seconds() // 3600)
                minuti = int((tempo_rimanente.total_seconds() % 3600) // 60)
                st.markdown(f"<p style='text-align:center;margin-top:4px;margin-bottom:0'>Tempo rimanente: {ore}h {minuti}m</p>", unsafe_allow_html=True)

                voti    = carica_voti_battaglia(battaglia["id"])
                voti_w1 = voti.get(waifu1["id"], 0)
                voti_w2 = voti.get(waifu2["id"], 0)
                totale  = voti_w1 + voti_w2
                perc_w1 = (voti_w1 / totale * 100) if totale > 0 else 50
                perc_w2 = (voti_w2 / totale * 100) if totale > 0 else 50
                voto_utente = carica_voto_utente(battaglia["id"], st.session_state.email_in_verifica)

                bg = _bg_base64()
                bg_src     = f"data:image/jpeg;base64,{bg}" if bg else ""
                bg_img_tag = f'<img class="battle-bg" src="{bg_src}" />' if bg_src else ""

                st.markdown(f"""
                <div class="battle-arena">
                    {bg_img_tag}
                    <div class="battle-fighters">
                        <div class="fighter-box fighter-left">
                            <img src="{waifu1['immagine_url']}" />
                        </div>
                        <div class="fighter-box fighter-right">
                            <img src="{waifu2['immagine_url']}" />
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown(f"### {waifu1['nome']}")
                    st.caption(f"{waifu1['serie']}")
                    votato1 = voto_utente == waifu1["id"]
                    if st.button("❤️‍🔥 Votato" if votato1 else "💖 Vota", key="vote_w1",
                                 use_container_width=True, type="primary" if votato1 else "secondary"):
                        ok, msg = vota_battaglia(battaglia["id"], st.session_state.email_in_verifica, waifu1["id"])
                        if ok:
                            st.rerun()
                        else:
                            st.error(msg)
                    st.progress(perc_w1 / 100)
                    st.markdown(f"**{perc_w1:.1f}%** ({voti_w1} voti)")
                    with st.expander("Info"):
                        st.markdown(f"**Altezza:** {waifu1['altezza']}")
                        st.markdown(f"**Peso:** {waifu1['peso']}")
                        st.markdown(f"**Misure:** {waifu1['misure']}")
                        st.markdown(f"**Doppiatrice:** {waifu1['doppiatrice']}")
                        if waifu1.get('birthday'):
                            st.markdown(f"**Birthday:** {waifu1['birthday']}")
                        st.markdown(f"**Personalità:** {waifu1['personalita']}")
                        st.markdown(f"**Curiosità:** {waifu1['curiosita']}")

                with col2:
                    st.markdown(f"### {waifu2['nome']}")
                    st.caption(f"{waifu2['serie']}")
                    votato2 = voto_utente == waifu2["id"]
                    if st.button("❤️‍🔥 Votato" if votato2 else "💖 Vota", key="vote_w2",
                                 use_container_width=True, type="primary" if votato2 else "secondary"):
                        ok, msg = vota_battaglia(battaglia["id"], st.session_state.email_in_verifica, waifu2["id"])
                        if ok:
                            st.rerun()
                        else:
                            st.error(msg)
                    st.progress(perc_w2 / 100)
                    st.markdown(f"**{perc_w2:.1f}%** ({voti_w2} voti)")
                    with st.expander("Info"):
                        st.markdown(f"**Altezza:** {waifu2['altezza']}")
                        st.markdown(f"**Peso:** {waifu2['peso']}")
                        st.markdown(f"**Misure:** {waifu2['misure']}")
                        st.markdown(f"**Doppiatrice:** {waifu2['doppiatrice']}")
                        if waifu2.get('birthday'):
                            st.markdown(f"**Birthday:** {waifu2['birthday']}")
                        st.markdown(f"**Personalità:** {waifu2['personalita']}")
                        st.markdown(f"**Curiosità:** {waifu2['curiosita']}")

                st.markdown("""
                    <script>
                    setTimeout(function() { window.location.reload(); }, 60000);
                    </script>
                """, unsafe_allow_html=True)

    # ── Tournament bracket — always visible ───────────────────────────────────
    from components.bracket import mostra_bracket

    # Show winner celebration if tournament is completed
    torneo = carica_torneo_attivo()
    if not torneo:
        tornei = carica_tutti_tornei()
        torneo = tornei[0] if tornei else None

    if torneo and torneo.get("stato") == "completed":
        tutte = carica_battaglie_torneo(torneo["id"])
        completed = sorted([b for b in tutte if b.get("vincitore_id")], key=lambda x: x["id"], reverse=True)
        vincitrice_id = completed[0]["vincitore_id"] if completed else None
        if vincitrice_id:
            w = carica_waifu_by_id(vincitrice_id)
            if w:
                st.balloons()
                st.markdown(f"""
                <div style="text-align:center;padding:2rem 1rem;background:linear-gradient(135deg,#2a2010,#1e1e2e);border-radius:16px;border:2px solid #f0c040;margin-bottom:1rem;">
                    <div style="font-size:2rem;margin-bottom:0.5rem;">🏆</div>
                    <div style="color:#f0c040;font-size:1.6rem;font-weight:bold;margin-bottom:0.5rem;">{w['nome']}</div>
                    <div style="color:#aaa;font-size:1rem;margin-bottom:1rem;">{w['serie']}</div>
                    <img src="{w['immagine_url']}" style="max-height:300px;border-radius:12px;object-fit:contain;"/>
                    <div style="color:#f0c040;font-size:1rem;margin-top:1rem;">Vincitrice del torneo — {torneo['nome']}</div>
                </div>
                """, unsafe_allow_html=True)

    mostra_bracket()
