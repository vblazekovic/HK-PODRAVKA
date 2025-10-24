
import streamlit as st
from db import get_conn, init_db
from pathlib import Path

st.title("Klupski podaci")
init_db()
conn = get_conn()
cur = conn.cursor()

# Učitavanje postojećeg zapisa
cur.execute("SELECT * FROM club WHERE id=1")
club = cur.fetchone()

with st.form("club_form"):
    st.subheader("Osnovni podaci")
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("KLUB (IME)", value=club["name"] if club else "")
        street = st.text_input("ULICA I KUĆNI BROJ", value=club["street"] if club else "")
        city = st.text_input("GRAD", value=club["city"] if club else "")
    with col2:
        postal = st.text_input("POŠTANSKI BROJ", value=club["postal"] if club else "")
        iban = st.text_input("IBAN RAČUN", value=club["iban"] if club else "")
        president = st.text_input("Predsjednik kluba", value=club["president"] if club else "")
    secretary = st.text_input("Tajnik kluba", value=club["secretary"] if club else "")
    submitted = st.form_submit_button("Spremi osnovne podatke")
    if submitted:
        if club:
            cur.execute("""UPDATE club SET name=?, street=?, city=?, postal=?, iban=?, president=?, secretary=? WHERE id=1""",
                        (name, street, city, postal, iban, president, secretary))
        else:
            cur.execute("""INSERT INTO club (id,name,street,city,postal,iban,president,secretary) VALUES (1,?,?,?,?,?,?,?)""",
                        (name, street, city, postal, iban, president, secretary))
        conn.commit()
        st.success("Spremljeno.")

st.divider()
st.subheader("Predsjedništvo i Nadzorni odbor")

tab1, tab2 = st.tabs(["Predsjedništvo", "Nadzorni odbor"])

with tab1:
    with st.form("board_add"):
        c1,c2,c3,c4 = st.columns(4)
        with c1: role = st.text_input("Uloga (npr. dopredsjednik)")
        with c2: full_name = st.text_input("Ime i prezime")
        with c3: phone = st.text_input("Kontakt broj")
        with c4: email = st.text_input("E-mail adresa")
        add = st.form_submit_button("Dodaj člana predsjedništva")
        if add and full_name:
            cur.execute("INSERT INTO board_members (role,full_name,phone,email) VALUES (?,?,?,?)",
                        (role, full_name, phone, email))
            conn.commit()
            st.success("Dodano.")
    st.write("Popis:")
    cur.execute("SELECT * FROM board_members ORDER BY id DESC")
    rows = cur.fetchall()
    for r in rows:
        cols = st.columns([2,3,3,4,1])
        cols[0].write(r["role"] or "")
        cols[1].write(r["full_name"])
        cols[2].write(r["phone"] or "")
        cols[3].write(r["email"] or "")
        if cols[4].button("Obriši", key=f"bm_del_{r['id']}"):
            cur.execute("DELETE FROM board_members WHERE id=?", (r["id"],))
            conn.commit()
            st.rerun()

with tab2:
    with st.form("super_add"):
        c1,c2,c3 = st.columns(3)
        with c1: full_name = st.text_input("Ime i prezime", key="sn_full")
        with c2: phone = st.text_input("Kontakt broj", key="sn_phone")
        with c3: email = st.text_input("E-mail adresa", key="sn_mail")
        add2 = st.form_submit_button("Dodaj člana nadzornog odbora")
        if add2 and full_name:
            cur.execute("INSERT INTO supervisory_members (full_name,phone,email) VALUES (?,?,?)",
                        (full_name, phone, email))
            conn.commit()
            st.success("Dodano.")
    st.write("Popis:")
    cur.execute("SELECT * FROM supervisory_members ORDER BY id DESC")
    rows = cur.fetchall()
    for r in rows:
        cols = st.columns([3,3,4,1])
        cols[0].write(r["full_name"])
        cols[1].write(r["phone"] or "")
        cols[2].write(r["email"] or "")
        if cols[3].button("Obriši", key=f"sn_del_{r['id']}"):
            cur.execute("DELETE FROM supervisory_members WHERE id=?", (r["id"],))
            conn.commit()
            st.rerun()

st.divider()
st.subheader("Dokumenti kluba")
uploaded = st.file_uploader("Upload (statut, pravilnici i dr.)", type=["pdf","docx","xlsx","jpg","png"], accept_multiple_files=True)
save_docs = st.button("Spremi dokumente")
docs_dir = Path("uploads/docs")
docs_dir.mkdir(parents=True, exist_ok=True)
if save_docs and uploaded:
    for f in uploaded:
        path = docs_dir / f.name
        with open(path, "wb") as out:
            out.write(f.getbuffer())
        cur.execute("INSERT INTO club_docs (title, filename, uploaded_at) VALUES (?,?,datetime('now'))", (f.name, str(path)))
    conn.commit()
    st.success("Dokumenti spremljeni.")

cur.execute("SELECT * FROM club_docs ORDER BY id DESC")
docs = cur.fetchall()
for d in docs:
    cols = st.columns([6,3,2,1])
    cols[0].write(d["title"])
    cols[1].write(d["uploaded_at"])
    with open(d["filename"], "rb") as fh:
        cols[2].download_button("Preuzmi", data=fh.read(), file_name=Path(d["filename"]).name)
    if cols[3].button("Obriši", key=f"doc_del_{d['id']}"):
        try: Path(d["filename"]).unlink(missing_ok=True)
        except Exception: pass
        cur.execute("DELETE FROM club_docs WHERE id=?", (d["id"],))
        conn.commit()
        st.rerun()
