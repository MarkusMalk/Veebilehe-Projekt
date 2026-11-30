#!/usr/bin/env python3

import html
import os
import re
import sqlite3
import sys
from urllib.parse import parse_qs

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

baas_tee = os.path.dirname(os.path.abspath(__file__))

if os.name == "nt":
    db_fail = os.path.join(baas_tee, "..", "instance", "retseptid.db")
    css_tee = "../static/css/style.css"
    pildi_kaust = "../static/retseptid"
else:
    db_fail = os.path.expanduser("~/public_html/instance/retseptid.db")
    css_tee = "/~markusmalk/static/css/style.css"
    pildi_kaust = "/~markusmalk/static/retseptid"

print("Content-Type: text/html; charset=utf-8")
print()

parameetrid = parse_qs(os.environ.get("QUERY_STRING", ""))
valitud_id = parameetrid.get("id", [""])[0].strip()

conn = sqlite3.connect(db_fail)
conn.row_factory = sqlite3.Row

if valitud_id.isdigit():
    retsept = conn.execute(
        "SELECT id, nimi, pilt, juhised FROM retseptid WHERE id = ?",
        (int(valitud_id),),
    ).fetchone()
else:
    retsept = conn.execute(
        "SELECT id, nimi, pilt, juhised FROM retseptid ORDER BY id LIMIT 1"
    ).fetchone()

koostisosad = []
dieedid = []

if retsept:
    r_id = retsept["id"]
    koostisosad = conn.execute(
        """
        SELECT k.nimi, rk.kogus, rk.uhik
        FROM retespti_koostisosad rk
        JOIN koostisosad k ON k.id = rk.koostisosa_id
        WHERE rk.retsepti_id = ?
        ORDER BY k.nimi
        """,
        (r_id,),
    ).fetchall()

    dieedid = conn.execute(
        """
        SELECT d.nimi
        FROM retsepti_dieedid rd
        JOIN dieedid d ON d.id = rd.dieedi_id
        WHERE rd.retsepti_id = ?
        ORDER BY d.nimi
        """,
        (r_id,),
    ).fetchall()

conn.close()

nimi = html.escape(retsept["nimi"]) if retsept and retsept["nimi"] else "Retsept"
pilt = html.escape((retsept["pilt"] or "").removeprefix("retseptid/").lstrip("/")) if retsept else ""
juhised_tekst = (retsept["juhised"] or "").strip() if retsept else ""

sammud = [
    re.sub(r"^\d+[\.)]\s*", "", r.strip())
    for r in re.sub(r"\s+(?=\d+[\.)]\s)", "\n", juhised_tekst).splitlines()
    if r.strip()
]

print(f"""<!DOCTYPE html>
<html lang="et">
<head>
    <meta charset="UTF-8">
    <title>{nimi}</title>
    <link rel="stylesheet" href="{html.escape(css_tee)}">
    <style>
        html, body {{
            margin: 0;
            padding: 0;
            min-height: 100%;
        }}
        body {{
            display: flex;
            justify-content: center;
            padding: 32px 16px;
            background: radial-gradient(circle at top, #2a1018 0%, #14070c 70%);
            color: #f6efe6;
            font-family: Georgia, serif;
        }}
        .retsepti-vaade {{
            width: 100%;
            max-width: 780px;
            margin: 0 auto;
            padding: 28px 32px;
            background: rgba(26, 10, 16, 0.9);
            border: 1px solid rgba(212, 175, 55, 0.45);
            border-radius: 14px;
            box-sizing: border-box;
        }}
        h1 {{
            margin: 0 0 22px;
            text-align: center;
            color: #f3d27a;
        }}
        .pildi-kast {{
            text-align: center;
            margin-bottom: 24px;
        }}
        .retsepti-pilt {{
            width: 100%;
            max-width: 340px;
            max-height: 220px;
            object-fit: cover;
            border-radius: 10px;
            border: 1px solid rgba(212, 175, 55, 0.5);
        }}
        .kast {{
            margin-top: 20px;
            padding: 18px 22px;
            background: rgba(14, 5, 9, 0.65);
            border: 1px solid rgba(212, 175, 55, 0.22);
            border-radius: 10px;
        }}
        h2, h3 {{
            margin-top: 0;
            color: #e8c365;
        }}
        ul, ol {{
            margin: 0;
            padding-left: 22px;
        }}
        li {{
            margin: 5px 0;
        }}
        .dieedid {{
            margin-top: 16px;
            padding-top: 14px;
            border-top: 1px dashed rgba(212, 175, 55, 0.25);
        }}
        .dieedi-silt {{
            display: inline-block;
            margin: 4px 6px 0 0;
            padding: 4px 11px;
            border-radius: 999px;
            border: 1px solid rgba(212, 175, 55, 0.45);
            color: #f5d882;
            font-size: 0.9rem;
        }}
    </style>
</head>
<body>
    <main class="retsepti-vaade">

    <!-- Nupp, millega saab tagasi retseptide nimekirja. -->
    <a href="/~markusmalk/cgi-bin/retseptid.py" class="btn tagasi-nupp">
        ← Tagasi retseptide juurde
    </a>

    <h1>{nimi}</h1>
""")

if not retsept:
    print("        <p>Retsepti ei leitud.</p>")
else:
    if pilt:
        print(f"""        <div class="pildi-kast">
            <img class="retsepti-pilt" src="{html.escape(pildi_kaust)}/{pilt}" alt="{nimi}">
        </div>""")

    print("""        <section class="kast">
            <h2>Koostisosad</h2>""")

    if koostisosad:
        print("            <ul>")
        for r in koostisosad:
            aine = html.escape(str(r["nimi"] or ""))
            kogus = html.escape(str(r["kogus"] or ""))
            uhik = html.escape(str(r["uhik"] or ""))
            lisa = f" – {kogus} {uhik}".strip() if (kogus or uhik) else ""
            print(f"                <li>{aine}{lisa}</li>")
        print("            </ul>")
    else:
        print("            <p>Koostisosad puuduvad.</p>")

    print("""            <div class="dieedid">
                <h3>Dieedid</h3>""")

    if dieedid:
        for d in dieedid:
            print(f'                <span class="dieedi-silt">{html.escape(str(d["nimi"]))}</span>')
    else:
        print("                <p>Dieedimärgised puuduvad.</p>")

    print("""            </div>
        </section>""")

    if sammud:
        print("""        <section class="kast">
            <h2>Valmistamine</h2>
            <ol>""")
        for samm in sammud:
            print(f"                <li>{html.escape(samm)}</li>")
        print("""            </ol>
        </section>""")

print("""    </main>
</body>
</html>""")