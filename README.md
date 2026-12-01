# Semantičko pretraživanje elektroinstalacijskih troškovnika

Završni projekt programa **Stručnjak/inja za umjetnu inteligenciju**, AI centar Lipik · Krunoslav Budimir · prosinac 2026.

Tražilica za stare troškovnike tvrtke UNIUS d.o.o. Korisnik upiše kratak opis stavke koju treba za ponudu, a tražilica ponudi **tri postojeće stavke** s izvornim opisom, jedinicom mjere i mjestom u Excelu (datoteka, list, redak). Odluku o tome odgovara li stavka donosi korisnik.

## Sadržaj repozitorija

| Datoteka | Što je |
|---|---|
| [`UNIUS_trazilica.ipynb`](UNIUS_trazilica.ipynb) | Colab bilježnica: priprema, tri metode, vrednovanje i ručna pretraga (odjeljak 13). Spremljena s ispisom na demo podacima. |
| [`demo.xlsx`](demo.xlsx) | Potpuno izmišljeni primjer: 8 stavki i 4 upita, za pokretanje bilježnice. |
| [`rezultati/`](rezultati) | Rezultati poslovnog pokusa od 27. 11. 2026.: metrike, graf, rezultati po upitu i popis testnih upita. |
| [`provjera_otiska.py`](provjera_otiska.py) | Ponovno izračunava otisak testnog skupa iz `rezultati/testni_upiti.csv`. |
| [`requirements.txt`](requirements.txt) | Korištene Python biblioteke. |

## Problem

Troškovnici iz prethodnih projekata čuvaju se na zajedničkom disku, razvrstani po godinama. Pri izradi nove ponude često znamo što trebamo, ali ne znamo kako je to nazvano u staroj ponudi: kolega traži *inverter*, a u troškovniku piše *pretvarač*; traži *kontaktor*, a piše *sklopnik*. Pretraga riječi (Ctrl+F) tada ne pomaže. U našoj bazi Ctrl+F za „inverter” pronalazi samo klima uređaj („inverterska tehnologija kompresora”), a ne stavku dobave pretvarača. Čak i kad naziv odgovara, treba provjeriti snagu, tip ili presjek.

## Podaci

- **Vlastiti podaci tvrtke UNIUS d.o.o.:** pet odabranih Excel listova iz arhive troškovnika, s područja javne rasvjete, helidroma, fotonaponske elektrane, crpnih stanica i elektroinstalacija zgrade.
- **Priprema:** u pet listova bilo je 258 pojava stavki. Opisi koji se protežu kroz više redaka spojeni su, a jednake kombinacije opisa i jedinice objedinjene. Rezultat je **250 jedinstvenih stavki** (ID `U001`–`U250`) s jedinicom mjere, datotekom, listom i retkom izvora.
- **Dopuštenje:** podaci se koriste uz pisano dopuštenje tvrtke UNIUS d.o.o. Poslovna baza i izvorne datoteke **ne objavljuju se**. U ovom repozitoriju nema opisa stavki iz baze, samo ID-jevi i rezultati.
- **Javni primjer:** `demo.xlsx` sadrži 8 izmišljenih stavki (`D001`–`D008`) iste strukture, da se bilježnica može pokrenuti.

## Metode

Sve tri metode pretražuju istih 250 stavki u istoj bilježnici.

| Metoda | Kako radi | Zašto |
|---|---|---|
| **TF-IDF** | Opisi se rastavljaju na nizove od 2 do 5 znakova; stavke se rangiraju po kosinusnoj sličnosti s upitom. | Tehničke oznake (`PP00Y`, `C16`, `NYY-J`) nose puno informacija. |
| **E5 + FAISS** | Predtrenirani višejezični model [`intfloat/multilingual-e5-small`](https://huggingface.co/intfloat/multilingual-e5-small) pretvara opise (`passage:`) i upite (`query:`) u vektore od 384 broja. Normalizirani vektori u FAISS `IndexFlatIP` daju kosinusnu sličnost. | Povezuje značenje, npr. *inverter* i *pretvarač*. |
| **RRF** | Spaja dvije rang-liste: stavka dobiva `1 / (60 + mjesto)` iz svake liste. | Ocjene TF-IDF-a i E5 nisu na istoj skali, pa se zbrajaju mjesta, a ne ocjene. |

Model nije dodatno treniran. Preuzima se automatski pri prvom pokretanju bilježnice.

## Vrednovanje

1. **45 testnih upita koje je formulirao AI:** 14 s točnom specifikacijom, 14 s alternativnim nazivom, 12 pitanja običnim jezikom i 5 upita za koje u bazi nema odgovarajuće stavke.
2. Za svaki upit su **prije pokretanja metoda** zapisani pravilo prihvatljivosti i svi prihvatljivi ID-jevi.
3. Tablica je zaključana. **Otisak testnog skupa: `d0c32309a608`** (provjera: `python provjera_otiska.py`).
4. Mjere, prema vježbi „Evaluacija RAG-a” iz modula obrade prirodnog jezika:
   - **Hit@3** – je li prihvatljiva stavka među prva tri prijedloga;
   - **Precision@3** – koji dio prva tri prijedloga je prihvatljiv;
   - **MRR@10** – 1 / mjesto prvog prihvatljivog prijedloga (0 ako nije među prvih deset).

Pokus je proveden u Google Colabu 27. 11. 2026. (scikit-learn 1.6.1, sentence-transformers 5.7.0, faiss-cpu 1.16.0).

## Rezultati

**40 upita s odgovorom:**

| Metoda | Hit@1 | Hit@3 | Precision@3 | MRR@10 |
|---|---|---|---|---|
| TF-IDF | 19/40 | 25/40 (62,5 %) | 0,250 | 0,560 |
| E5 | 20/40 | 27/40 (67,5 %) | 0,258 | 0,589 |
| Kombinacija RRF | 19/40 | 26/40 (65,0 %) | 0,258 | 0,574 |

**Hit@3 po vrsti upita:**

| Vrsta upita | TF-IDF | E5 | RRF |
|---|---|---|---|
| Točna specifikacija | 14/14 | 14/14 | 14/14 |
| Alternativni naziv | 8/14 | 8/14 | 8/14 |
| Pitanje običnim jezikom | 3/12 | 5/12 | 4/12 |

![Usporedba metoda: Hit@3, Precision@3 i MRR@10](rezultati/graf_metode_test_d0c32309a608.png)

**Tumačenje.** Metode su podjednake. Kad upit sadrži oznaku, sve tri pronalaze stavku (14/14). E5 pomaže samo kod pitanja običnim jezikom, gdje ima dva pogotka više od TF-IDF-a. E5 je u odnosu na TF-IDF bolji na 10 upita, jednak na 22 i lošiji na 8. Jedan upit mijenja Hit@3 za 2,5 postotna boda, pa razlika od dva upita nije dovoljna za zaključak da je jedna metoda bolja.

**Gdje se metode razlikuju.** Na 22 od 40 upita sve tri metode imaju prihvatljivu stavku među prva tri, na 9 to ovisi o metodi, a 9 upita promašuju sve tri. Mjesto prve prihvatljive stavke za nekoliko upita:

| Upit | TF-IDF | E5 | RRF | Što pokazuje |
|---|---|---|---|---|
| T19 „inverter za fotonaponsku elektranu 20 kW” | 91. | 2. | >10 | Drugi naziv: E5 prepoznaje pretvarač. |
| T29 „Čime spriječiti kondenzaciju vlage u ormaru zimi?” | >10 | >10 | >10 | Sve tri nude kondenzatorsku bateriju: slična riječ, drugo značenje. |
| T35 „Kako hladiti tehnički kontejner s opremom ljeti?” | 4. | 4. | 2. | Kombinacija podiže klima uređaj među prva tri. |
| T38 „Kako napraviti rastavljivi spoj žice i trake za mjerenje uzemljenja?” | >10 | 1. | 7. | Kombinacija može i spustiti dobar rezultat. |

**Upiti bez odgovora.** Tražilica uvijek nešto ponudi. Za „frekventni pretvarač 7,5 kW” TF-IDF nudi pretvarače od 4 kW, a za „IP kameru za video nadzor” E5 nudi vjetrulju za helidrom sa sličnošću 0,84. Sličnost prvog prijedloga kod E5 za pet upita bez odgovora iznosi 0,83–0,89, pa iz nje nije moguće postaviti pouzdan prag za „ovoga nema u bazi”. Zato tražilica uvijek prikazuje izvorni opis i izvor, a korisnik provjerava specifikaciju.

Detaljni rezultati su u mapi [`rezultati/`](rezultati): `sazetak.csv`, `po_vrsti.csv`, `po_upitu.csv` (prva tri prijedloga i mjesto prvog pogotka za svaki upit i metodu), `bez_odgovora.csv` i `testni_upiti.csv`.

## Ograničenja i sljedeći koraci

**Ograničenja**
- Testne upite formulirao je AI, a prihvatljive stavke označila je jedna osoba.
- 40 upita s odgovorom je malo: jedan upit = 2,5 postotna boda.
- Nema praga koji bi pouzdano javio da tražene stavke nema u bazi.
- Mali višejezični model nije prilagođen stručnom nazivlju (kontaktor, šuko, FID).

**Sljedeći koraci**
- Ponoviti vrednovanje na stvarnim upitima kolega koji sastavljaju ponude.
- Mali rječnik struke za upit: kontaktor → sklopnik, šuko → priključnica sa zaštitnim kontaktom, FID → RCD, inverter → pretvarač.
- Isprobati veći višejezični model.
- Izmjeriti uštedu vremena pri izradi ponude.

## Pokretanje

**U Google Colabu (preporučeno):**
1. Preuzmi `UNIUS_trazilica.ipynb` i `demo.xlsx`.
2. Na [colab.research.google.com](https://colab.research.google.com) odaberi **Datoteka → Prenesi bilježnicu** i otvori `UNIUS_trazilica.ipynb`.
3. Ostavi `SKUP = "razvoj"` i odaberi **Izvršno okruženje → Pokreni sve**. Kad odjeljak 2 zatraži datoteku, odaberi `demo.xlsx`. Prvo pokretanje traje 2–4 minute jer se preuzima model E5.
4. Metrike su u odjeljku 7. U odjeljku 13 upiši vlastiti upit, odaberi metodu i pokreni obrazac. Na demo podacima „zidni rack 9U” vraća `D003`.

Na demo podacima sve tri metode imaju 3/3 jer demo ima samo tri upita s odgovorom. Brojke iz poglavlja *Rezultati* zahtijevaju internu bazu, koja se ne objavljuje.

**Lokalno:** `pip install -r requirements.txt`, zatim u ćeliji 0 postavi `PUTANJA_EXCEL = "demo.xlsx"` i pokreni bilježnicu u Jupyteru.

## Korištenje AI alata

Pri izradi koda i dokumentacije koristio sam AI asistente (ChatGPT i Claude). Testne upite formulirao je AI, kako je navedeno u poglavlju *Vrednovanje*. Sve korake sam provjerio i mogu ih objasniti.

## Autor

Krunoslav Budimir · završni projekt, AI centar Lipik, program Stručnjak/inja za umjetnu inteligenciju.
