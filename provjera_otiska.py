"""Provjera otiska testnog skupa.

Iz datoteke rezultati/testni_upiti.csv ponovno izračunava otisak na isti način
kao bilježnica UNIUS_trazilica.ipynb (odjeljak 3). Ispis d0c32309a608 znači da su
upiti, vrste i prihvatljivi ID-jevi isti kao u pokusu od 27. 11. 2026.

Pokretanje:  python provjera_otiska.py
"""
import csv
import hashlib
import re
from pathlib import Path

DATOTEKA = Path(__file__).parent / "rezultati" / "testni_upiti.csv"


def razdvoji_id(tekst):
    return [dio.upper() for dio in re.split(r"[,;\s]+", tekst) if dio]


with open(DATOTEKA, encoding="utf-8", newline="") as f:
    redovi = [{k: (v or "").strip() for k, v in red.items()} for red in csv.DictReader(f)]

redovi.sort(key=lambda r: r["ID upita"])
sadrzaj = "\n".join(
    f"{r['ID upita']}|{r['Upit']}|{r['Vrsta']}|{','.join(sorted(razdvoji_id(r['Prihvatljivi ID-jevi'])))}"
    for r in redovi
)
otisak = hashlib.sha256(sadrzaj.encode("utf-8")).hexdigest()[:12]
print(f"Upita: {len(redovi)} · otisak: {otisak}")
