
import streamlit as st
import pandas as pd
from db import get_conn, init_db

st.title("Prisustvo")
init_db()
conn = get_conn()
cur = conn.cursor()

st.subheader("1) Upis prisustva trenera (sesija)")
with st.form("sess"):
    date = st.date_input("Datum")
    coach = st.text_input("Trener koji vodi")
    cur.execute("SELECT DISTINCT COALESCE(group_name,'(prazno)') as g FROM members WHERE active=1 ORDER BY g")
    groups = [r["g"] for r in cur.fetchall()]
    group = st.selectbox("Grupa", groups)
    time_from = st.text_input("Vrijeme OD (npr. 18:00)")
    time_to = st.text_input("Vrijeme DO (npr. 19:30)")
    place = st.selectbox("Mjesto", ["DORANA SJEVER","IGRALIŠTE ANG","IGRALIŠTE SREDNJA","Drugo (upiši ručno)"])
    if place == "Drugo (upiši ručno)":
        place = st.text_input("Mjesto - upis")
    save = st.form_submit_button("Spremi sesiju")
    if save:
        cur.execute("""INSERT INTO attendance_sessions (date,coach,group_name,time_from,time_to,place) VALUES (?,?,?,?,?,?)""",
                    (str(date), coach, group, time_from, time_to, place))
        conn.commit()
        st.success("Sesija spremljena.")

st.divider()
st.subheader("2) Evidencija prisustva članova")
cur.execute("SELECT id, date, coach, group_name FROM attendance_sessions ORDER BY id DESC")
sess = cur.fetchall()
if sess:
    label_map = {f"{s['id']} | {s['date']} | {s['group_name']} | {s['coach']}": s["id"] for s in sess}
    sel = st.selectbox("Odaberi sesiju", list(label_map.keys()))
    sid = label_map[sel]

    # default group members
    cur.execute("SELECT id, full_name FROM members WHERE active=1 AND COALESCE(group_name,'(prazno)')=(SELECT group_name FROM attendance_sessions WHERE id=?) ORDER BY full_name", (sid,))
    members = cur.fetchall()
    ids = [m["id"] for m in members]
    names = [m["full_name"] for m in members]
    checks = st.multiselect("Označi prisutne", names)

    # allow adding others
    cur.execute("SELECT id, full_name FROM members WHERE active=1 ORDER BY full_name")
    all_map = {r["full_name"]: r["id"] for r in cur.fetchall()}
    extra = st.multiselect("Dodaj članove iz drugih grupa (po imenu)", list(all_map.keys()))
    for nm in extra:
        if nm not in checks:
            checks.append(nm)

    if st.button("Spremi prisustvo"):
        # clear old and set new
        cur.execute("DELETE FROM attendance_members WHERE session_id=?", (sid,))
        for nm in checks:
            mid = all_map.get(nm)
            if mid:
                cur.execute("INSERT INTO attendance_members (session_id, member_id, present) VALUES (?,?,1)", (sid, mid))
        conn.commit()
        st.success("Prisustvo spremljeno.")

    st.subheader("Statistika za odabrani mjesec")
    month = st.selectbox("Mjesec (YYYY-MM)", sorted({s['date'][:7] for s in sess}, reverse=True))
    # treneri statistika
    cur.execute("""SELECT coach, COUNT(*) as treninga FROM attendance_sessions WHERE substr(date,1,7)=? GROUP BY coach""", (month,))
    st.write("Treneri:", pd.DataFrame(cur.fetchall()))
    # sati po treneru
    cur.execute("""SELECT coach, SUM((julianday(date||' '||time_to)-julianday(date||' '||time_from))*24) as sati
                   FROM attendance_sessions WHERE substr(date,1,7)=? GROUP BY coach""", (month,))
    st.write("Sati po treneru (procjena):", pd.DataFrame(cur.fetchall()))
    # dolasci po članu
    cur.execute("""
        SELECT m.full_name, COUNT(am.id) as dolazaka
        FROM attendance_members am
        JOIN members m ON m.id=am.member_id
        JOIN attendance_sessions s ON s.id=am.session_id
        WHERE substr(s.date,1,7)=? AND am.present=1
        GROUP BY m.full_name ORDER BY dolazaka DESC
    """, (month,))
    st.write("Dolasci po sportašu/sportašici:", pd.DataFrame(cur.fetchall()))
else:
    st.info("Nema sesija. Najprije kreirajte sesiju gore.")
