
import streamlit as st
import pandas as pd
from db import get_conn, init_db

st.title("Statistika")
init_db()
conn = get_conn()
cur = conn.cursor()

st.subheader("Filteri")
cur.execute("SELECT DISTINCT kind FROM competitions")
kinds = ["(sve)"] + [r["kind"] for r in cur.fetchall()]
cur.execute("SELECT DISTINCT age_group FROM competitions")
ages = ["(sve)"] + [r["age_group"] for r in cur.fetchall()]
cur.execute("SELECT DISTINCT style FROM competitions")
styles = ["(sve)"] + [r["style"] for r in cur.fetchall()]
cur.execute("SELECT id, full_name FROM members ORDER BY full_name")
mems = {"(svi)": None}
for r in cur.fetchall(): mems[r["full_name"]] = r["id"]

c1,c2,c3,c4 = st.columns(4)
with c1: f_kind = st.selectbox("Vrsta natjecanja", kinds)
with c2: f_age = st.selectbox("Uzrast", ages)
with c3: f_style = st.selectbox("Stil", styles)
with c4: f_member = st.selectbox("Sportaš/sportašica", list(mems.keys()))

query = """
SELECT m.full_name, c.kind, c.age_group, c.style, c.date_from, r.bouts_total, r.wins, r.losses, r.placement
FROM results r
JOIN members m ON m.id = r.member_id
JOIN competitions c ON c.id = r.competition_id
WHERE 1=1
"""
params = []
if f_kind != "(sve)":
    query += " AND c.kind=?"; params.append(f_kind)
if f_age != "(sve)":
    query += " AND c.age_group=?"; params.append(f_age)
if f_style != "(sve)":
    query += " AND c.style=?"; params.append(f_style)
if mems[f_member] is not None:
    query += " AND r.member_id=?"; params.append(mems[f_member])

cur.execute(query, params)
rows = cur.fetchall()
df = pd.DataFrame(rows) if rows else pd.DataFrame(columns=["full_name","kind","age_group","style","date_from","bouts_total","wins","losses","placement"])
st.dataframe(df)

st.subheader("Sažetak po sportašu")
if not df.empty:
    agg = df.groupby("full_name").agg(
        borbi=("bouts_total","sum"),
        pobjeda=("wins","sum"),
        poraza=("losses","sum"),
        medalja=("placement", lambda s: (s<=3).sum())
    ).reset_index()
    st.dataframe(agg)
    st.download_button("Preuzmi CSV sažetka", data=agg.to_csv(index=False).encode("utf-8"), file_name="statistika_sazetak.csv")
else:
    st.info("Nema podataka za odabrane filtere.")
