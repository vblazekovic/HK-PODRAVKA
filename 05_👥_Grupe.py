
import streamlit as st
import pandas as pd
from db import get_conn, init_db

st.title("Grupe")
init_db()
conn = get_conn()
cur = conn.cursor()

st.subheader("Dodaj/obriši grupu")
with st.form("add_group"):
    gname = st.text_input("Naziv grupe (npr. U13 dječaci)")
    add = st.form_submit_button("Dodaj")
    if add and gname:
        try:
            cur.execute("INSERT INTO groups (name) VALUES (?)",(gname,))
            conn.commit()
            st.success("Dodano.")
        except Exception as e:
            st.error("Već postoji ili greška.")
cur.execute("SELECT * FROM groups ORDER BY name")
groups = cur.fetchall()
for g in groups:
    cols = st.columns([6,1,1])
    cols[0].write(g["name"])
    if cols[1].button("Obriši", key=f"delg_{g['id']}"):
        cur.execute("DELETE FROM groups WHERE id=?", (g["id"],))
        conn.commit()
        st.rerun()

st.divider()
st.subheader("Članovi po grupama")
cur.execute("SELECT DISTINCT COALESCE(group_name,'(prazno)') AS g FROM members WHERE active=1 ORDER BY g")
opt_groups = [r["g"] for r in cur.fetchall()]
sel = st.selectbox("Grupa", opt_groups)
cur.execute("SELECT id, full_name, email_athlete FROM members WHERE active=1 AND COALESCE(group_name,'(prazno)')=? ORDER BY full_name", (sel,))
rows = cur.fetchall()
if rows:
    for r in rows:
        c1,c2,c3 = st.columns([4,3,3])
        c1.write(r["full_name"])
        c2.write(r["email_athlete"] or "")
        target = c3.text_input("Premjesti u grupu", key=f"move_{r['id']}")
        if target:
            cur.execute("UPDATE members SET group_name=? WHERE id=?", (target, r["id"]))
            conn.commit()
            st.success("Premješten.")
            st.rerun()
else:
    st.info("Nema članova u grupi.")

st.divider()
st.subheader("Excel import/export rasporeda po grupama")
cur.execute("SELECT full_name, COALESCE(group_name,'') AS group_name FROM members WHERE active=1 ORDER BY full_name")
df = pd.DataFrame(cur.fetchall())
if not df.empty:
    st.download_button("Preuzmi Excel (trenutno stanje)", data=df.to_csv(index=False).encode("utf-8"), file_name="grupe_trenutno.csv")
up = st.file_uploader("Uvoz CSV (kolone: full_name, group_name)", type=["csv"])
if up:
    dfu = pd.read_csv(up)
    cnt=0
    for _,row in dfu.iterrows():
        cur.execute("UPDATE members SET group_name=? WHERE full_name=?", (row.get("group_name") or "", row.get("full_name") or ""))
        cnt+=1
    conn.commit()
    st.success(f"Ažurirano {cnt} članova.")
