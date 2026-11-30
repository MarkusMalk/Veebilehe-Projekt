#!/home/markusmalk/.venv/bin/python3

# Impordime vajalikud moodulid andmebaasiga töötamiseks,
import sqlite3
import html
from urllib.parse import parse_qs
import os


# Määrame andmebaasi asukoha vastavalt sellele,
# kas programmi käivitatakse Windowsi arvutis või serveris.
if os.name == "nt":
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    DB_PATH = os.path.join(SCRIPT_DIR, "..", "instance", "retseptid.db")
else:
    DB_PATH = os.path.expanduser("~/public_html/instance/retseptid.db")


# Loeme veebiaadressilt kasutaja sisestatud otsinguteksti
# ja valitud dieedid, mida kasutatakse retseptide filtreerimiseks.
params = parse_qs(os.environ.get("QUERY_STRING", ""))
otsi = params.get("otsi", [""])[0]
valitud_dieedid = params.get("dieet", [])

# Määrame veebilehe HTML-i kodeeringu.
print("Content-Type: text/html; charset=utf-8\n")


try:
    # Loome ühenduse SQLite'i andmebaasiga.
    # row_factory võimaldab päringute tulemusi kasutada veergude nimede järgi.
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    # Koostame SQL-päringu retseptide otsimiseks nime järgi.
    sql = """
        SELECT r.id, r.nimi, r.pilt
        FROM retseptid r
        WHERE r.nimi LIKE ?
    """

    andmed = [f"%{otsi}%"]

    # Kui kasutaja on valinud dieedid, lisame päringule vastava filtri.
    # Retsepti näidatakse ainult siis, kui see vastab kõigile valitud dieetidele.
    if valitud_dieedid:
        kohad = ",".join("?" for _ in valitud_dieedid)

        sql += f"""
            AND r.id IN (
                SELECT rd.retsepti_id
                FROM retsepti_dieedid rd
                WHERE rd.dieedi_id IN ({kohad})
                GROUP BY rd.retsepti_id
                HAVING COUNT(DISTINCT rd.dieedi_id) = ?
            )
        """

        andmed.extend(valitud_dieedid)
        andmed.append(len(valitud_dieedid))

    # Järjestame leitud retseptid nime järgi ja käivitame päringu.
    sql += " ORDER BY r.nimi"
    retseptid = conn.execute(sql, andmed).fetchall()

    # Loeme andmebaasist kõik dieedid,
    # mida kuvatakse veebilehel filtreerimisvõimalustena.
    dieedid = conn.execute("""
        SELECT id, nimi
        FROM dieedid
        ORDER BY nimi
    """).fetchall()

except Exception as e:
    # Andmebaasiga seotud vea korral kuvame veateate.
    print(f"<pre>VIGA: {html.escape(str(e))}</pre>")
    raise


# Loome HTML-dokumendi alguse ja lisame veebilehele CSS- ning JavaScripti failid.
print("""
<!DOCTYPE html>
<html lang="et">

<head>
    <meta charset="UTF-8">
    <title>Retseptid</title>
    <link rel="stylesheet" href="/~markusmalk/static/css/style.css">
    <script src="/~markusmalk/static/js/script.js" defer></script>
</head>

<body>
<h1 class="bordered">Retseptid</h1>
""")


# Loome otsinguvormi, kus kasutaja saab sisestada retsepti nime
# ja avada dieetide valimiseks filtri.
print(f"""
<form action="/~markusmalk/cgi-bin/retseptid.py" method="GET">

    Otsi:
    <input type="text" name="otsi" value="{html.escape(otsi)}">
    <input type="submit" value="Otsi" class="button">

    <br><br>

    <button type="button" class="collapsible">Filter</button>
    <div class="content">
""")


# Kuvame kõik andmebaasis olevad dieedid märkeruutudena.
# Varem valitud dieedid jäävad uue otsingu tegemisel märgituks.
for dieet in dieedid:
    nimi = html.escape(dieet["nimi"])
    dieet_id = str(dieet["id"])
    checked = "checked" if dieet_id in valitud_dieedid else ""

    print(f"""
        <label>
            <input type="checkbox" name="dieet"
                   value="{html.escape(dieet_id)}" {checked}>
            {nimi}
        </label>
    """)


# Sulgeme otsinguvormi ja loome ala, kuhu kuvatakse retseptid.
print("""
    </div>

</form>
<br>

<div class="retseptide-grid">
""")


# Käime leitud retseptid ükshaaval läbi ja kuvame igaühe eraldi kaardina.
# Retsepti pildile vajutades saab kasutaja liikuda vastava retsepti lehele.
for retsept in retseptid:
    retsepti_id = retsept["id"]
    nimi = html.escape(retsept["nimi"])
    pilt = html.escape(retsept["pilt"])

    print(f"""
    <article class="retsepti-kaart">
        <a href="/~markusmalk/cgi-bin/retsept.py?id={retsepti_id}">
            <img class="retsepti-pilt"
                 src="/~markusmalk/static/retseptid/{pilt}"
                 alt="{nimi}">
        </a>

        <h2 class="retsepti-nimi">{nimi}</h2>
        <div class="dieedi-grid"></div>
    </article>
    """)


# Kui otsingule ei vasta ükski retsept, kuvame kasutajale vastava teate.
if not retseptid:
    print("<p>Andmebaasis pole veel vastavaid retsepte.</p>")


# Lõpetame HTML-dokumendi ja sulgeme andmebaasiühenduse.
print("""
</div>
</body>
</html>
""")

conn.close()