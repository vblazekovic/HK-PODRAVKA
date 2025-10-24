
import pandas as pd
from io import BytesIO

def members_template():
    cols = ["full_name","dob(YYYY-MM-DD)","gender(m/ž)","oib","residence","email_athlete",
            "email_parent","id_number","id_valid_until(YYYY-MM-DD)","id_issuer",
            "passport_number","passport_valid_until(YYYY-MM-DD)","passport_issuer",
            "is_competitor(0/1)","is_veteran(0/1)","group_name"]
    df = pd.DataFrame(columns=cols)
    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="clanovi")
    bio.seek(0)
    return bio.getvalue()

def results_template(members_lookup:list[str]):
    cols = ["member_full_name","category","style(GR/FS/WW/BW/MODIFICIRANO)",
            "bouts_total","wins","losses","placement(1-100)",
            "wins_detail(name,club; name,club; ...)","losses_detail(name,club; ...)","notes"]
    df = pd.DataFrame(columns=cols)
    df2 = pd.DataFrame({"members": members_lookup})
    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="rezultati")
        df2.to_excel(writer, index=False, sheet_name="clanovi_za_odabir")
    bio.seek(0)
    return bio.getvalue()

COUNTRIES = [
("Hrvatska","HRV"),("Slovenija","SVN"),("Srbija","SRB"),("Bosna i Hercegovina","BIH"),
("Crna Gora","MNE"),("Mađarska","HUN"),("Italija","ITA"),("Austrija","AUT"),("Njemačka","DEU"),
("Francuska","FRA"),("Španjolska","ESP"),("Ujedinjeno Kraljevstvo","GBR"),("Poljska","POL"),
("Rumunjska","ROU"),("Bugarska","BGR"),("Turska","TUR"),("Grčka","GRC"),("Švedska","SWE"),
("Norveška","NOR"),("Finska","FIN"),("Danska","DNK"),("Nizozemska","NLD"),("Belgija","BEL"),
("Švicarska","CHE"),("Češka","CZE"),("Slovačka","SVK"),("Ukrajina","UKR"),("Litva","LTU"),
("Latvija","LVA"),("Estonija","EST"),("SAD","USA"),("Kanada","CAN"),("Meksiko","MEX"),
("Brazil","BRA"),("Argentina","ARG"),("Japan","JPN"),("Kina","CHN"),("Indija","IND"),
("Iran","IRN"),("Gruzija","GEO"),("Azerbajdžan","AZE"),("Armenija","ARM"),("Kazahstan","KAZ"),
("Kirgistan","KGZ"),("Uzbekistan","UZB"),("Mongolija","MNG"),("Koreja (Južna)","KOR"),
("Australija","AUS"),("JAR","ZAF"),("Egipat","EGY")
]
