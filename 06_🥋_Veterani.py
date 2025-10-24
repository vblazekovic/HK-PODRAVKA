
import streamlit as st
import pandas as pd
from db import get_conn, init_db

st.title("Veterani")
init_db()
conn = get_conn()
cur = conn.cursor()

cur.execute("SELECT * FROM members WHERE is_veteran=1 AND active=1 ORDER BY full_name")
rows = cur.fetchall()
if rows:
    for r in rows:
        st.markdown(f"**{r['full_name']}** — {r['email_athlete'] or ''}")
        c1,c2,c3 = st.columns(3)
        if c1.button("E-mail", key=f"va_{r['id']}"):
            st.info(f"mailto:{r['email_athlete']}")
        if c2.button("Promijeni grupu", key=f"vg_{r['id']}"):
            st.session_state[f"edit_{r['id']}"] = True
        if c3.button("Obriši", key=f"vd_{r['id']}"):
            cur.execute("DELETE FROM members WHERE id=?", (r["id"],))
            conn.commit()
            st.rerun()
        if st.session_state.get(f"edit_{r['id']}"):
            with st.form(f"form_{r['id']}"):
                new_group = st.text_input("Nova grupa", value=r["group_name"] or "")
                ok = st.form_submit_button("Spremi")
                if ok:
                    cur.execute("UPDATE members SET group_name=? WHERE id=?", (new_group, r["id"]))
                    conn.commit()
                    st.success("Ažurirano.")
                    st.session_state[f"edit_{r['id']}"]=False
                    st.rerun()
else:
    st.info("Nema upisanih veterana.")
