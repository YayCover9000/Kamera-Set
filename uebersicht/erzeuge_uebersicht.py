#!/usr/bin/env python3
"""Liest objektive.csv, schreibt VERGLEICH.md und uebersicht/objektive.png (Habe vs. Vorschläge)."""
import csv, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
rows = list(csv.DictReader(open(os.path.join(HERE, "objektive.csv"), encoding="utf-8"), delimiter=";"))
for r in rows:
    for k in ("fmin", "fmax", "blende_weit", "blende_tele"):
        r[k] = float(r[k])

owned_af = [r for r in rows if r["status"] == "habe"]


def covered(r, pool):
    """Anteil des Bereichs von r (logarithmisch), der von Objektiven in pool abgedeckt ist."""
    a, b = math.log(r["fmin"]), math.log(r["fmax"] * (1.0 if r["fmax"] > r["fmin"] else 1.08))
    if b <= a:
        b = a + 0.08
    ivs = sorted((math.log(p["fmin"]), math.log(max(p["fmax"], p["fmin"] * 1.08))) for p in pool)
    tot, cur = 0.0, a
    for lo, hi in ivs:
        lo, hi = max(lo, cur), min(hi, b)
        if hi > lo:
            tot += hi - lo
            cur = hi
    return tot / (b - a)


def bewertung(r):
    c = covered(r, owned_af)
    if c < 0.25:
        return "schließt Lücke", c
    if c > 0.75:
        return "Dopplung", c
    return "teilweise Dopplung", c


fast_owned = [p for p in owned_af + [x for x in rows if x["status"] == "habe_manuell"] if p["blende_weit"] <= 2.8]


def licht(r):
    if r["blende_weit"] > 2.8:
        return "nein (f/%g)" % r["blende_weit"]
    c = covered(r, [p for p in owned_af if p["blende_weit"] <= 2.8])
    return "lichtstark, Bereich noch frei" if c < 0.15 else "lichtstark, Bereich teils schon lichtstark da"


# ---- Markdown ----
out = ["# Vergleich: Was ich habe vs. Vorschläge", "",
       "Automatisch erzeugt aus `uebersicht/objektive.csv` mit `python3 uebersicht/erzeuge_uebersicht.py`. "
       "Brennweiten real (DX: x1,5 = Kleinbild). \"Lücke\" = Bereich, den kein vorhandenes AF-Objektiv an der D7500 abdeckt. "
       "Preisangaben sind Schätzungen/Angebotsstände, keine geprüften Marktdaten.", "",
       "![Übersicht](uebersicht/objektive.png)", "", "## Habe", "",
       "| Objektiv | Bereich | Blende | AF an D7500 | Hinweis |", "|---|---|---|---|---|"]
for r in rows:
    if r["status"] != "vorschlag":
        rng = "%g–%g mm" % (r["fmin"], r["fmax"]) if r["fmax"] > r["fmin"] else "%g mm" % r["fmin"]
        bl = "f/%g" % r["blende_weit"] + ("–%g" % r["blende_tele"] if r["blende_tele"] != r["blende_weit"] else "")
        out.append("| %s | %s | %s | %s | %s |" % (r["name"], rng, bl, r["af"], r["preis_info"]))
out += ["", "## Vorschläge gegen Bestand", "",
        "| Objektiv | Bereich | Blende | Wirkung auf den Bestand | Abgedeckt vom Bestand | Lichtstärke | Stand/Preis |",
        "|---|---|---|---|---|---|---|"]
for r in sorted([x for x in rows if x["status"] == "vorschlag"], key=lambda x: (bewertung(x)[1], x["fmin"])):
    w, c = bewertung(r)
    rng = "%g–%g mm" % (r["fmin"], r["fmax"]) if r["fmax"] > r["fmin"] else "%g mm" % r["fmin"]
    bl = "f/%g" % r["blende_weit"] + ("–%g" % r["blende_tele"] if r["blende_tele"] != r["blende_weit"] else "")
    li = licht(r)
    if "Dopplung" in w and li.startswith("lichtstark, Bereich noch frei"):
        w += " (aber lichtstärker)"
    out.append("| %s | %s | %s | **%s** | %d %% | %s | %s |" % (r["name"], rng, bl, w, round(c * 100), li, r["preis_info"]))
open(os.path.join(ROOT, "VERGLEICH.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")

# ---- Grafik ----
col = {"habe": "#2a6fdb", "habe_manuell": "#9aa5b1", "vorschlag": "#e8872a"}
order = [("habe", "Habe (AF an D7500)"), ("habe_manuell", "Habe (manuell, M42-Adapter)"), ("vorschlag", "Vorschläge")]
fig, ax = plt.subplots(figsize=(11, 9))
y, ticks, labels = 0, [], []
ax.axvspan(8, 18, color="#e8872a", alpha=0.10)
ax.text(8.4, -0.9, "Lücke unter 18 mm", fontsize=9, color="#b25c0c", va="bottom")
for st, title in order:
    grp = sorted([r for r in rows if r["status"] == st], key=lambda r: (r["fmin"], r["fmax"]))
    ax.text(7.2, y - 0.2, title, fontsize=10, fontweight="bold", va="bottom", ha="left")
    y += 1
    for r in grp:
        hi = max(r["fmax"], r["fmin"] * 1.08)
        hatch = "//" if st == "habe_manuell" else None
        ax.barh(y, hi - r["fmin"], left=r["fmin"], height=0.62, color=col[st], hatch=hatch,
                edgecolor="white", alpha=0.95)
        bl = "f/%g" % r["blende_weit"] + ("–%g" % r["blende_tele"] if r["blende_tele"] != r["blende_weit"] else "")
        star = " ★" if st == "vorschlag" and r["preis_info"].startswith("⭐") else ""
        fast = "  ⚡" if r["blende_weit"] <= 2.8 else ""
        ax.text(hi * 1.04, y, r["name"] + "  " + bl + fast + star, va="center", fontsize=8.5)
        y += 1
    y += 0.6
ax.set_xscale("log")
ax.set_xlim(7.2, 2600)
ax.set_xticks([10, 14, 18, 24, 35, 50, 70, 105, 140, 200, 300, 600])
ax.set_xticklabels(["10", "14", "18", "24", "35", "50", "70", "105", "140", "200", "300", "600"])
ax.set_xlabel("Brennweite in mm (real an DX; x1,5 = Kleinbild)    ⚡ = f/2.8 oder lichtstärker    ★ = aktueller Fund")
ax.set_yticks([])
ax.invert_yaxis()
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.grid(axis="x", alpha=0.25)
ax.set_title("Objektive: Bestand vs. Vorschläge (Nikon D7500, DX)", fontsize=13)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "objektive.png"), dpi=130)
print("ok")
