import streamlit as st
from utils.auth import do_logout
from utils.waifu_db import is_admin


def mostra_sidebar():
    with st.sidebar:
        st.markdown(f"## \U0001f464 Profilo di **{st.session_state.username}**")
        avatar_url = st.session_state.get("avatar_url", "")
        if avatar_url:
            st.markdown(
                f"""<div style="width:64px;height:64px;border-radius:50%;
                    overflow:hidden;margin:0 auto 12px;">
                    <img src="{avatar_url}" width="64" height="64"
                         style="object-fit:cover;width:100%;height:100%;">
                    </div>""",
                unsafe_allow_html=True,
            )
        else:
            iniziale = st.session_state.username[0].upper() if st.session_state.username else "?"
            st.markdown(
                f"""<div style="width:64px;height:64px;border-radius:50%;
                    background:linear-gradient(135deg,#667eea,#764ba2);
                    display:flex;align-items:center;justify-content:center;
                    font-size:28px;font-weight:700;color:white;margin:0 auto 12px;">
                    {iniziale}</div>""",
                unsafe_allow_html=True,
            )

        st.divider()
        st.markdown("### Navigazione")

        st.markdown("""
            <style>
            ul[data-testid="stSidebarNavItems"]      { display: none !important; }
            div[data-testid="stSidebarNavSeparator"] { display: none !important; }
            [data-testid="stSidebar"] [data-testid="stVerticalBlock"] { height: 100%; }
            .nav-spacer { min-height: 45vh; }
            </style>
        """, unsafe_allow_html=True)

        if st.button("\U0001f3e0 Dashboard", use_container_width=True):
            st.session_state.pagina = "dashboard"
            st.rerun()
        if st.button("\u2699\ufe0f Il mio Account", use_container_width=True):
            st.session_state.pagina = "account"
            st.rerun()
        
        # Admin panel button (only for admins)
        if is_admin(st.session_state.email_in_verifica):
            if st.button("🔧 Admin Panel", use_container_width=True):
                st.session_state.pagina = "admin"
                st.rerun()

        st.markdown('<div class="nav-spacer"></div>', unsafe_allow_html=True)
        st.divider()
        if st.button("\U0001f6aa Logout", use_container_width=True):
            do_logout()
