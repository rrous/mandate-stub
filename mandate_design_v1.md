# MANDATE — designový dokument v1

Navazuje na v0 (Ruler, kabinet, Happiness→Motivace, tajné cíle s veřejnou kategorií, 10 kol).
v1 zachycuje **akční model, mapu a feature karty** dohodnuté v této session. Ekonomika a křivka motivace záměrně odloženy (§8).

---

## 1. Akční model: slovesa × tokeny

Hráč nemá pevný seznam akcí — má **4 slovesa** (typy akcí) a ke každému **3 tokeny politiků** (bez karet, jen tokeny). Motivace = kolik tokenů smí v kole položit (start 3, max ~7).

| Sloveso | Default doma (bez lodi) | Na feature kartě (loď na místě) |
|---|---|---|
| **Věda** | výzkum techu | základna, pozorování (pirátů, světů…) |
| **Průmysl** | výroba lodě v doku | důl, stavby, těžba |
| **Vojenství** | — | znič/dobuj feature; blokáda, útok (default na mapě) |
| **Vyjednávání** | festival: +1 happiness | najmutí (piráti…), dohody, obchod |

- **Pohyb je vždy součástí akce** (žádná samostatná akce pohyb).
- **Průzkum není sloveso** — viditelnost systémů je automat daný tech dosahem od stanice; techy průzkumu/motorů dosah rozšiřují.
- Osobnosti (na rozdíl od politiků) **mají kartu** a definované typy dostupných akcí + politickou typologii (pacifista, racionalista…) — mechanika použití a přestupu do opozice otevřená (§8).

### Aktivace systémů (à la TI, upraveno)

- Položení tokenu = aktivace systému; **max 1 token od každého typu slovesa na systém a kolo** (různé typy se v jednom systému kombinovat smí).
- **Jen vlastní token zamyká vlastní loď** — loď ze systému s vlastním tokenem se nesmí pohnout; cizí tokeny nic neblokují (soft-blokáda tokeny neexistuje, blokáda je vojenská akce).
- Loď může v jednom systému provést více různých akcí (různá slovesa).
- Tokeny se **čistí ve stavové fázi**.

**Strukturální důsledky (zdarma, bez pravidel navíc):**
- festival cap: domov = 1 systém → max +1 happiness/kolo z festivalu;
- opakování slovesa stojí šířku (více systémů → dolet, lodě) → výroba lodí je přirozený multiplikátor;
- loď reálně 1 přesun/kolo.

---

## 2. Start hráče (4 hráči, prototyp v0)

- Dok-stanice + **1 univerzální loď** (Enterprise-typ: unese vědu, boj, transport Osobnosti/surovin, drobné opravy…), síla 1, motivace 3.
- Viditelné od T1: **domovský systém + přesně 3 privátní systémy ringu 1** (karty vidí jen hráč). Frontier (ring 2+) = jen existence.
- Domov: **fixní karty dle frakce** (možná výběr ze 2). Domov určuje úvodní zaměření civilizace a funguje jako **multiplikátor bodů za kategorii cílů** (silná páka — kalibrovat až s bodováním).

---

## 3. Mapa

- **Fixní síťový graf** (uzly + hrany) pro 4 hráče — plná kontrola nad: 3 privátní sousedé/hráč, překryv viditelnosti od ringu 2–3 (kontakt ~T2–3), max vzdálenost 6–8.
- Zkratky (černé díry / wormholes) = extra hrany, případně feature karty (anomálie).
- „Dál = cennější + nebezpečnější" fyzicky: **balíček karet per ring**.
- Modulární dlaždice = modul na později.

---

## 4. Feature karty

**Životní cyklus:** karta lícem dolů na souřadnici → průzkum (dosah) ji odhalí **jen objeviteli** (token barvy hráče = peek právo) → využití = flip lícem nahoru + token stavby → zničení stavby = sundej token, karta zůstává; jednorázová se odhodí. **Karta nikdy neopouští systém** (výjimka: transport Osobnosti domů).

- V ruce hráč nedrží nic; „kartografická data" = peek právo. Exkluzivní obchod s mapami = modul na později (sdílet lze, předat ne).
- Exploatace je veřejná (token stavby vidí všichni), obsah karty ne.
- Tokeny staveb: důl / věd. stanice / dok; max počet na typ dán technologií (~6/typ).

### Anatomie karty = mini-menu sloves

Karta definuje, co s ní které sloveso udělá, **včetně morální ceny** (happiness/opozice) u dané volby:

```
PIRÁTSKÉ HNÍZDO (ring 1)
⚔ Vojenství: znič → jednorázově 2 suroviny
🤝 Vyjednávání: najmi → loď 0/1, −1 happiness
🔬 Věda: pozoruj → odhal 1 kartu sousedního systému
```

### Ringové balíčky

- **Ring 1** = mírné/školící, ale **konfliktní volby už od začátku** (piráti, nezávislé světy). Návrh kvót na hráče: 1× konflikt, 1× ekonomika, 1× divoká (open — §8).
- **Ring 2+** = tytéž typy s podmínkou (síla, tech, transport) a ~2× výnosem.
- **Osobnosti**: vzácné, až od ringu 2; gate = transport lodí domů. Mohou mít i jiná uplatnění než kabinet (plnění cílů…).
- **Osobnost přemístěná domů je politik vždy** — i mimo kabinet; i neaktivní Osobnost hrozí opozicí.

---

## 5. Happiness a motivace

- Happiness roste plněním cílů a akcemi, klesá opozicí; **mění se i během tahu** — pokud záměr akce vyvolá opozici a pokles motivace, akce nemusí proběhnout.
- Festival tím dostává druhou funkci: **buffer/pojistka** proti zrušení akce.
- Křivka happiness → motivace (prahová tabulka 3…7 akcí): **nedořešeno, blokátor kalibrace** (§8).

---

## 6. Iniciativa a pořadí

- **Iniciativa rotuje po směru hodinových ručiček ve stavové fázi.**
- Držitel ji smí místo posunu **darovat** (vyjednávací měna à la Mluvčí TI).
- Karty „krádež iniciativy" jen jako **vzácný nález**; hrají se ve stavové fázi.
- Pořadí aktivací uvnitř kola: pracovní předpoklad **střídání po 1 tokenu** (kdo vyčerpal motivaci, pasuje) — explicitně nepotvrzeno (§8).

---

## 7. Trace T1 (sanity check)

Všechna 4 slovesa živá od první aktivace: věda (výzkum doma / stanice v ringu 1), průmysl (loď v doku / důl), vojenství (piráti v ringu 1), vyjednávání (festival / najmutí pirátů). Podmínka: ring-1 setup garantuje každému hráči ≥1 konfliktní a ≥1 ekonomickou kartu → kvótované podbalíčky, ne čistý los.

---

## 8. Otevřené body

1. **Ekonomika** — stojí basic akce zdroje? startovní zásoba? (odloženo touto session)
2. **Křivka happiness → motivace** — prahová tabulka; blokuje kalibraci festivalu i morálních cen na kartách
3. **Pravidlo proti dvojímu účtování opozice** — feature karta říká *co se stane*, Osobnosti (▲/▼, typologie) *kdo reaguje*; jedno pravidlo, řešit spolu s typologií Osobností; možná modifikace motivace: + za akci na features, − za opozici
4. **Kvóty ring-1 balíčku** (1 konflikt / 1 ekonomika / 1 divoká?)
5. **Konkrétní graf mapy pro 4 hráče** (symetrie, vzdálenost domovů, zkratky)
6. **Tech tabulka** — dynamicky tier vs. obor; průzkumy/motory jako techy dosahu
7. **Pořadí aktivací uvnitř kola** — potvrdit střídání po 1 tokenu
8. **Fyzický komfort peek mechaniky** (mimo TTS) — duplikátní mini-karty / log sheet; známý dluh
9. **Exkluzivní obchod s kartografickými daty** — modul
10. **Max stavby/typ přes tech** (~6) — kalibrace
