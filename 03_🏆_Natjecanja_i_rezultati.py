
import streamlit as st
import pandas as pd
from db import get_conn, init_db
from utils import COUNTRIES, results_template
from pathlib import Path

st.title("Natjecanja i rezultati")
init_db()
conn = get_conn()
cur = conn.cursor()

KINDS = ["PRVENSTVO HRVATSKE","MEĐUNARODNI TURNIR","REPREZENTATIVNI NASTUP",
         "HRVAČKA LIGA ZA SENIORE","MEĐUNARODNA HRVAČKA LIGA ZA KADETE",
         "REGIONALNO PRVENSTVO","LIGA ZA DJEVOJČICE","OSTALO"]
STYLES = ["GR","FS","WW","BW","MODIFICIRANO"]
AGES = ["POČETNICI","U11","U13","U15","U17","U20","U23","SENIORI"]

st.subheader("Unos natjecanja")
with st.form("comp_form"):
    c1,c2,c3 = st.columns(3)
    with c1:
        kind = st.selectbox("Vrsta natjecanja", KINDS)
        custom_kind = st.text_input("Drugo (ako je OSTALO)")
        date_from = st.date_input("Datum od")
        date_to = st.date_input("Datum do")
    with c2:
        place = st.text_input("Mjesto natjecanja")
        style = st.selectbox("Hrvački stil", STYLES)
        age_group = st.selectbox("Uzrast", AGES)
        country_name = st.selectbox("Država", [c[0] for c in COUNTRIES])
    with c3:
        code_map = {c[0]:c[1] for c in COUNTRIES}
        country_code = st.text_input("Kratica države (3 slova)", value=code_map.get(country_name,""))
        team_rank = st.number_input("Ekipni poredak (mjesto)", min_value=0, step=1)
        club_participants = st.number_input("Broj naših natjecatelja", min_value=0, step=1)
        total_participants = st.number_input("Broj natjecatelja ukupno", min_value=0, step=1)
        total_clubs = st.number_input("Broj klubova", min_value=0, step=1)
        total_countries = st.number_input("Broj zemalja", min_value=0, step=1)
    st.caption("Treneri: upiši imena odvojena zarezom.")
    coaches_str = st.text_input("Trener(i)")
    notes = st.text_area("Zapažanje trenera / tekst za web i društvene mreže")
    photos = st.file_uploader("Upload slika s natjecanja", accept_multiple_files=True, type=["jpg","jpeg","png"])
    save = st.form_submit_button("Spremi natjecanje")

    if save:
        gal_dir = Path("uploads/competitions")
        gal_dir.mkdir(parents=True, exist_ok=True)
        saved_names = []
        for f in photos or []:
            p = gal_dir / f.name
            with open(p, "wb") as out: out.write(f.getbuffer())
            saved_names.append(str(p))
        cur.execute("""
        INSERT INTO competitions (kind,custom_kind,date_from,date_to,place,style,age_group,country,country_code,
            team_rank,club_participants,total_participants,total_clubs,total_countries,coaches,notes,gallery)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (kind, custom_kind, str(date_from), str(date_to), place, style, age_group, country_name, country_code,
              int(team_rank), int(club_participants), int(total_participants), int(total_clubs), int(total_countries),
              coaches_str, notes, ";".join(saved_names)))
        conn.commit()
        st.success("Natjecanje spremljeno.")

st.divider()
st.subheader("Rezultati po natjecanju")

# Select competition
cur.execute("SELECT id, kind, custom_kind, date_from, place FROM competitions ORDER BY id DESC")
comps = cur.fetchall()
if comps:
    comp_map = {f"{c['id']} | {c['kind']} | {c['date_from']} | {c['place']}": c["id"] for c in comps}
    sel = st.selectbox("Odaberi natjecanje", list(comp_map.keys()))
    comp_id = comp_map[sel]

    # Add results manually
    with st.form("result_add"):
        # members list
        cur.execute("SELECT id, full_name FROM members WHERE active=1 ORDER BY full_name")
        mems = cur.fetchall()
        mem_map = {m["full_name"]: m["id"] for m in mems}
        member_name = st.selectbox("Član", list(mem_map.keys()) if mem_map else ["(nema članova)"])
        category = st.text_input("Kategorija (npr. U17/60kg)")
        style_r = st.selectbox("Stil", STYLES)
        c1,c2,c3,c4 = st.columns(4)
        with c1: bouts = st.number_input("Ukupno borbi", min_value=0, step=1)
        with c2: wins = st.number_input("Pobjeda", min_value=0, step=1)
        with c3: losses = st.number_input("Poraza", min_value=0, step=1)
        with c4: placement = st.number_input("Plasman (1-100)", min_value=0, max_value=100, step=1)
        wins_detail = st.text_area("Pobjede (ime, klub; …)")
        losses_detail = st.text_area("Porazi (ime, klub; …)")
        notes_r = st.text_area("Napomena")
        add_res = st.form_submit_button("Dodaj rezultat")
        if add_res and mem_map:
            cur.execute("""
            INSERT INTO results (competition_id,member_id,category,style,bouts_total,wins,losses,placement,notes,wins_detail,losses_detail)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
            """,(comp_id, mem_map[member_name], category, style_r, int(bouts), int(wins), int(losses), int(placement), notes_r, wins_detail, losses_detail))
            conn.commit()
            st.success("Rezultat dodan.")

    # Excel import/export template for results
    st.markdown("**Uvoz rezultata iz Excela**")
    cur.execute("SELECT full_name FROM members WHERE active=1 ORDER BY full_name")
    names = [r["full_name"] for r in cur.fetchall()]
    st.download_button("Preuzmi prazni predložak za rezultate", data=results_template(names), file_name="predlozak_rezultati.xlsx")
    up = st.file_uploader("Učitaj Excel s rezultatima", type=["xlsx"], key="res_xlsx")
    if up:
        df = pd.read_excel(up)
        cnt = 0
        # build member map again
        cur.execute("SELECT id, full_name FROM members")
        mem_map2 = {m["full_name"]: m["id"] for m in cur.fetchall()}
        for _, row in df.iterrows():
            mname = row.get("member_full_name")
            mid = mem_map2.get(mname)
            if not mid: continue
            cur.execute("""
            INSERT INTO results (competition_id,member_id,category,style,bouts_total,wins,losses,placement,notes,wins_detail,losses_detail)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
            """,(comp_id, mid, row.get("category") or "", str(row.get("style(GR/FS/WW/BW/MODIFICIRANO)")),
                 int(row.get("bouts_total") or 0), int(row.get("wins") or 0), int(row.get("losses") or 0),
                 int(row.get("placement(1-100)") or 0), row.get("notes") or "", row.get("wins_detail(name,club; name,club; ...)") or "",
                 row.get("losses_detail(name,club; ...)") or ""))
            cnt += 1
        conn.commit()
        st.success(f"Uvezeno {cnt} rezultata.")

    st.divider()
    st.subheader("Pregled rezultata")
    cur.execute("""
    SELECT r.id, m.full_name, r.category, r.style, r.bouts_total, r.wins, r.losses, r.placement
    FROM results r JOIN members m ON r.member_id=m.id
    WHERE r.competition_id=? ORDER BY r.placement ASC NULLS LAST
    """, (comp_id,))
    rows = cur.fetchall()
    if rows:
        st.dataframe(pd.DataFrame(rows))
else:
    st.info("Nema unesenih natjecanja. Prvo spremite natjecanje gore.")
