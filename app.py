
import streamlit as st
from db import init_db
from pathlib import Path

st.set_page_config(page_title="HK Podravka Admin", page_icon="🐓", layout="wide")
init_db()

# Header
col_logo, col_title = st.columns([1,5])
with col_logo:
    if Path("assets/logo.png").exists():
        st.image("assets/logo.png", width=72)
with col_title:
    st.markdown("<h2 style='margin-bottom:0'>HK Podravka — Administracija</h2>", unsafe_allow_html=True)
    st.caption("Kontakt: hsk-podravka@gmail.com")

st.info("Koristite lijevi meni (Pages) za navigaciju kroz **8 podstranica**: Klupski podaci, Članovi, Natjecanja i rezultati, Statistika, Grupe, Veterani, Prisustvo, Obavijesti. Aplikacija je responzivna za mobitele.")
st.markdown("---")
st.markdown("**Napomena:** Baza je SQLite (`hkp.db`) i kreira se lokalno. Dokumenti se spremaju u `uploads/`.")
