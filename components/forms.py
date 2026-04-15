import streamlit as st
from utils.validators import analizza_password


def mostra_barra_password(password: str):
    info = analizza_password(password)
    perc = int((info["punteggio"] / 4) * 100)
    st.markdown(
        f"""<div style="background:#e0e0e0;border-radius:6px;height:8px;width:100%;">
            <div style="background:{info['colore']};width:{perc}%;height:8px;border-radius:6px;"></div>
            </div><small style="color:{info['colore']};font-weight:600;">
            Forza: {info['etichetta']}</small>""",
        unsafe_allow_html=True,
    )
    for r in info["requisiti_mancanti"]:
        st.caption(f"\u274c {r}")
