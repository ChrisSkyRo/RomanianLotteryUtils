# Romanian Lottery Utils

[English](README.md) | **Română**

Un set de tool-uri în Python pentru analiza loteriei române 6/49 și construirea de sisteme reduse adaptate unui buget. Acoperă întregul workflow:

- **Colectarea datelor:** adună și verifică încrucișat peste 2000 de extrageri din mai multe surse (HTML, PDF și extragere automată de pe web)
- **Statistici:** frecvența numerelor, distanțele dintre poziții, raportul par/impar și analiza tiparelor
- **Sisteme reduse:** generează sisteme cu garanții verificate și le completează cu numerele alese de tine
- **Indice de câștig:** calculează exact cum se comportă un sistem când ai între 3 și 6 numere câștigătoare în grupul tău

> **Înainte să joci:** nu încurajez jocul la loto. Dacă nu te poți opri sau cineva drag se confruntă cu această problemă, proiectul nu este o soluție magică. Scopul lui este doar să reducă presiunea financiară, ajutându-te să joci controlat, cu un buget fix. Extragerile sunt aleatorii, iar în medie tot pierzi bani.

## Instalare

```bash
pip install -r requirements.txt
```

Rulează toate scripturile din folderul proiectului; căile fișierelor sunt relative.

## Date

| Fișier | Rol |
|---|---|
| `historical_loto_data/source1.html`, `source2.pdf` | sursele inițiale |
| `historical_loto_numbers.txt` | cele două surse combinate (`ZZ.LL.AAAA: n n n n n n`) |
| `historical_data.csv` | setul principal de date, creat inițial de pe loto49.ro (`Date,Num1..Num6`) |
| `missing_draws.txt` | extrageri lipsă, identificate și adăugate manual |

| Script | Ce face |
|---|---|
| `get_historical_data.py` | prelucrează HTML-ul și PDF-ul în fișierul TXT (PDF-ul e folosit doar pentru datele dinaintea celor din HTML) |
| `loto_scraper.py` | reconstruiește CSV-ul de pe loto49.ro, după ce face o copie de rezervă a fișierului vechi |
| `compare_sources.py` | raportează diferențele dintre CSV și TXT |
| `add_latest_draws.py` | **actualizarea obișnuită:** adaugă extragerile noi în CSV |

Ambele scripturi de reconstruire suprascriu fișierul rezultat, deci modificările manuale nu sunt preluate. `loto_scraper.py` salvează o copie a CSV-ului vechi (`historical_data_backup_*.csv`); `get_historical_data.py` nu face copie de rezervă pentru TXT.

## Analiză

| Script | Ce face |
|---|---|
| `get_loto_statistics.py` | scrie `loto_statistics.txt`, apoi deschide un meniu interactiv de interogări |
| `check_historical_data_patterns.py [csv]` | arată cât de des au apărut tipare care „par rare” |

## Sisteme reduse

Un sistem este scris în **poziții de la 1 la 12**, nu în numere de loto, și este citit din `test_system.txt`:

```
[[1, 2, 3, 4, 5, 6],
 [1, 2, 3, 7, 8, 9]]
```

| Script | Ce face |
|---|---|
| `reduced_system.py` | generează un sistem „3 din 3” (15 variante, minimul cunoscut); copiază rezultatul în `test_system.txt` |
| `search_best_n_ticket_system.py` | caută sisteme „3 din 4” cu n ≥ 6 variante; rapoartele ajung în `best_n_systems/n/`. Se oprește cu Ctrl+C |
| `winning_index.py [fișier]` | tabelul de câștiguri al unui sistem, salvat în `reports/` |
| `fill_system.py` | înlocuiește pozițiile cu cele 12 numere ale tale |
| `get_optimal_tickets_for_system.py` | găsește așezarea numerelor cu cele mai puține tipare (`--pool`, `--top`) |

„3 din 4” înseamnă: dacă se extrag cel puțin 4 dintre cele 12 numere ale tale, cel puțin o variantă nimerește minimum 3.

Workflow: pune un sistem în `test_system.txt` → verifică-l cu `winning_index.py` → așază-ți numerele cu `get_optimal_tickets_for_system.py`.

## Module comune

`wheeling.py` (căutare), `analysis.py` (tabele de câștiguri), `system_io.py` (fișiere de sistem), `loto49_source.py` (prelucrarea site-ului).

## Limitări cunoscute

- La căutarea sistemelor, raportul „maximum” (Categoria I) nu oferă informații utile: pentru un n fix, valoarea este mereu n/924.
- Parserul depinde de structura HTML actuală a site-ului loto49.ro.

## Concluzie

Pe baza cercetării mele, cea mai bună metodă de a juca cu un grup de 12 numere este un **sistem „3 din 4” cu 6 variante**. Este cel mai mic sistem pe care l-am găsit care păstrează această garanție, așa că limitează costul și păstrează un grup generos de numere.

Garanția se aplică doar când se extrag cel puțin 4 dintre cele 12 numere ale tale, ceea ce se întâmplă cam la 1 din 39 de extrageri (2,6%), iar premiul s-ar putea să nu acopere costul celor 6 variante.
