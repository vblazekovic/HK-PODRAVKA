
import streamlit as st
import pandas as pd
from db import get_conn, init_db

st.title("Obavijesti")
init_db()
conn = get_conn()
cur = conn.cursor()

st.subheader("Kreiraj obavijest")
cur.execute("SELECT DISTINCT COALESCE(group_name,'(prazno)') AS g FROM members WHERE active=1 ORDER BY g")
groups = [r["g"] for r in cur.fetchall()]
g = st.selectbox("Odaberi grupu za primatelje (opcionalno)", ["(bez filtera)"] + groups)
cur.execute("SELECT id, full_name, email_athlete, email_parent, group_name FROM members WHERE active=1 ORDER BY full_name")
rows = cur.fetchall()
recips = []
for r in rows:
    if g != "(bez filtera)" and (r["group_name"] or "(prazno)") != g:
        continue
    if r["email_athlete"]: recips.append(r["email_athlete"])
    if r["email_parent"]: recips.append(r["email_parent"])

subject = st.text_input("Naslov")
body = st.text_area("Poruka")
st.write(f"Primatelja (ukupno): **{len(recips)}**")
if recips:
    st.download_button("Preuzmi CSV primatelja", data=pd.DataFrame({"email":recips}).to_csv(index=False).encode("utf-8"), file_name="primatelji.csv")

if st.button("Spremi obavijest"):
    cur.execute("INSERT INTO notices (created_at, subject, body, recipients) VALUES (datetime('now'), ?, ?, ?)", (subject, body, ";".join(recips)))
    conn.commit()
    st.success("Obavijest spremljena.")

st.divider()
st.subheader("Arhiva obavijesti")
cur.execute("SELECT id, created_at, subject, length(recipients) as rc FROM notices ORDER BY id DESC")
hist = cur.fetchall()
if hist:
    st.dataframe(pd.DataFrame(hist))
else:
    st.info("Još nema obavijesti.")
