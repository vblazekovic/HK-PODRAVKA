
import streamlit as st
import pandas as pd
from db import get_conn, init_db
from utils import members_template
from io import BytesIO
from datetime import datetime

st.title("Članovi")
init_db()
conn = get_conn()
cur = conn.cursor()

st.subheader("Dodaj / Uredi člana")
with st.form("member_add"):
    c1,c2,c3 = st.columns(3)
    with c1:
        full_name = st.text_input("Ime i prezime")
        dob = st.date_input("Datum rođenja", value=None)
        gender = st.selectbox("Spol", ["","m","ž"])
        oib = st.text_input("OIB")
        residence = st.text_input("Mjesto prebivališta")
        group_name = st.text_input("Grupa (npr. U13 dječaci)")
    with c2:
        email_athlete = st.text_input("E-mail sportaša")
        email_parent = st.text_input("E-mail roditelja")
        id_number = st.text_input("Broj osobne iskaznice")
        id_valid = st.date_input("Vrijedi do (OI)", value=None)
        id_issuer = st.text_input("Izdavatelj OI")
        is_competitor = st.checkbox("Aktivni natjecatelj/ica")
        is_veteran = st.checkbox("Veteran")
    with c3:
        passport_number = st.text_input("Broj putovnice")
        passport_valid = st.date_input("Vrijedi do (putovnica)", value=None)
        passport_issuer = st.text_input("Izdavatelj putovnice")
        consent = st.file_uploader("Privola (upload)", type=["pdf","jpg","png"])
        med = st.file_uploader("Liječnička potvrda (upload)", type=["pdf","jpg","png"])
        med_valid = st.date_input("Liječnička vrijedi do", value=None)
    submit = st.form_submit_button("Spremi člana")
    if submit and full_name:
        # Save files
        from pathlib import Path
        uploads = Path("uploads/members")
        uploads.mkdir(parents=True, exist_ok=True)
        consent_path = med_path = None
        if consent:
            consent_path = str(uploads / f"consent_{full_name}_{consent.name}")
            with open(consent_path, "wb") as out: out.write(consent.getbuffer())
        if med:
            med_path = str(uploads / f"medical_{full_name}_{med.name}")
            with open(med_path, "wb") as out: out.write(med.getbuffer())
        cur.execute("""
        INSERT INTO members (full_name,dob,gender,oib,residence,email_athlete,email_parent,
            id_number,id_valid_until,id_issuer,passport_number,passport_valid_until,passport_issuer,
            is_competitor,is_veteran,group_name,consent_file,medical_file,medical_valid_until)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            full_name, str(dob) if dob else None, gender, oib, residence, email_athlete, email_parent,
            id_number, str(id_valid) if id_valid else None, id_issuer, passport_number, str(passport_valid) if passport_valid else None, passport_issuer,
            1 if is_competitor else 0, 1 if is_veteran else 0, group_name, consent_path, med_path, str(med_valid) if med_valid else None
        ))
        conn.commit()
        st.success("Član spremljen.")

st.divider()
st.subheader("Uvoz članova iz Excela")
st.download_button("Preuzmi predložak", data=members_template(), file_name="predlozak_clanovi.xlsx")
file = st.file_uploader("Uvezi Excel (.xlsx)", type=["xlsx"])
if file:
    df = pd.read_excel(file)
    cnt=0
    for _,row in df.iterrows():
        cur.execute("""
        INSERT INTO members (full_name,dob,gender,oib,residence,email_athlete,email_parent,
            id_number,id_valid_until,id_issuer,passport_number,passport_valid_until,passport_issuer,
            is_competitor,is_veteran,group_name)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            row.get("full_name"), str(row.get("dob(YYYY-MM-DD)")) if pd.notna(row.get("dob(YYYY-MM-DD)")) else None,
            (str(row.get("gender(m/ž)")).lower() if pd.notna(row.get("gender(m/ž)")) else ""),
            str(row.get("oib") or ""), row.get("residence") or "",
            row.get("email_athlete") or "", row.get("email_parent") or "",
            str(row.get("id_number") or ""), str(row.get("id_valid_until(YYYY-MM-DD)")) if pd.notna(row.get("id_valid_until(YYYY-MM-DD)")) else None,
            row.get("id_issuer") or "", str(row.get("passport_number") or ""),
            str(row.get("passport_valid_until(YYYY-MM-DD)")) if pd.notna(row.get("passport_valid_until(YYYY-MM-DD)")) else None,
            row.get("passport_issuer") or "",
            int(row.get("is_competitor(0/1)") or 0), int(row.get("is_veteran(0/1)") or 0),
            row.get("group_name") or ""
        ))
        cnt+=1
    conn.commit()
    st.success(f"Uvezeno {cnt} članova.")

st.divider()
st.subheader("Popis članova")
cur.execute("SELECT * FROM members WHERE active=1 ORDER BY id DESC")
rows = cur.fetchall()
for r in rows:
    red = False
    if r["medical_valid_until"]:
        try:
            days = (pd.to_datetime(r["medical_valid_until"]) - pd.Timestamp.now()).days
            if days <= 14:
                red = True
        except: pass
    if red:
        st.markdown(f"<div style='background:#ffe6e6;padding:6px;border:1px solid #ff0000;border-radius:8px'><b>{r['full_name']}</b> — Liječnička istječe: {r['medical_valid_until']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"**{r['full_name']}**")

    cols = st.columns([2,2,1,1,2,1,1,1,1])
    cols[0].write(r["email_athlete"] or "")
    cols[1].write(r["email_parent"] or "")
    cols[2].write("Natjecatelj" if r["is_competitor"] else "-")
    cols[3].write("Veteran" if r["is_veteran"] else "-")
    cols[4].write(r["group_name"] or "")
    if cols[5].button("Uredi", key=f"edit_{r['id']}"):
        st.session_state[f"edit_{r['id']}"]=True
    if cols[6].button("E-mail sportašu", key=f"mail_a_{r['id']}"):
        st.info(f"mailto:{r['email_athlete']}")
    if cols[7].button("E-mail roditelju", key=f"mail_p_{r['id']}"):
        st.info(f"mailto:{r['email_parent']}")
    if cols[8].button("Obriši", key=f"del_{r['id']}"):
        cur.execute("DELETE FROM members WHERE id=?", (r["id"],))
        conn.commit()
        st.rerun()

    if st.session_state.get(f"edit_{r['id']}"):
        with st.form(f"edit_form_{r['id']}"):
            n1,n2 = st.columns(2)
            with n1:
                new_group = st.text_input("Grupa", value=r["group_name"] or "")
                new_email_a = st.text_input("E-mail sportaša", value=r["email_athlete"] or "")
                new_email_p = st.text_input("E-mail roditelja", value=r["email_parent"] or "")
            with n2:
                new_med_until = st.date_input("Liječnička vrijedi do", value=pd.to_datetime(r["medical_valid_until"]).date() if r["medical_valid_until"] else None)
            ok = st.form_submit_button("Spremi izmjene")
            if ok:
                cur.execute("UPDATE members SET group_name=?, email_athlete=?, email_parent=?, medical_valid_until=? WHERE id=?",
                            (new_group, new_email_a, new_email_p, str(new_med_until) if new_med_until else None, r["id"]))
                conn.commit()
                st.success("Ažurirano.")
                st.session_state[f"edit_{r['id']}"]=False
                st.rerun()
