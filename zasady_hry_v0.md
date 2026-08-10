# Zásady fungující hry — v0

Obecné zásady dobrého designu deskové hry, formulované tak, aby byly logicky/matematicky testovatelné.
Ověřeno proti Through the Ages (TtA) a Concordii. Určeno k instancování pro konkrétní hry (Mandate, hotelová hra).

---

## 1. Zásady

Každá zásada patří do třídy podle způsobu ověření:
**A = strukturální** (checklist na papíře, před prototypem) · **B = rovnovážná** (simulace/EGTA) · **C = percepční** (živí hráči).

| # | Zásada | Formulace | Test | Třída |
|---|---|---|---|---|
| **Z1** | Férovost pořadí | Pořadí hráčů ani startovní pozice neposkytuje nikomu významnou výhodu. | Win-rate podle pozice: max odchylka od 1/n < ε (Monte Carlo, identické strategie na všech pozicích). | B |
| **Z2** | Více vítězných strategií | Neexistuje jediná vítězná strategie; čím více funkčních strategií a taktik, tím lépe. Více strategií musí obstát i ve vzájemné konkurenci. | Exploatovatelnost < X; replikátor přežije ≥ K strategií; entropie rovnováhy ≥ Y. Navíc: (a) v matici A existuje **cyklus dominance** délky ≥ 3 (A>B>C>A) — bez cyklu rozmanitost dlouhodobě kolabuje; (b) **exploiter test**: cílené hledání best response proti rovnovážné směsi nenajde strategii s výhodou > X. | B |
| **Z3** | Každá volba se počítá | Každá volba hráče má znatelný vliv na výsledek. Hra neobsahuje kosmetické a udržovací volby — co nevyžaduje skutečné rozhodnutí, běží automaticky. | Globální citlivostní analýza: **Sobolův index** rozhodovacího bodu (podíl na rozptylu výsledku) ≥ δ; bod s indexem ≈ 0 = kosmetický → odstranit nebo automatizovat. | B (simulace) + C (praxe) |
| **Z4** | Hra určí vítěze | Hra téměř vždy skončí vítězstvím jednoho hráče; remíza je vzácná výjimka, ne obvyklý výsledek. | P(remíza) < p; rozdíly konečných skóre nejsou nahloučené u nuly. | B |
| **Z5** | Vzájemné ovlivňování | Hra jednoho hráče významně ovlivňuje herní možnosti ostatních — omezuje je, a ideálně i rozšiřuje. Vliv má tři podoby: **ničení / soutěž o společné zdroje / prospěch i pro druhé**. Designér vědomě rozhodne, které podoby ve hře jsou a které ne. | (a) Výplata hráče i závisí na strategii j: rozptyl A[i,·] přes sloupce významně > 0 (test „hry na jednom stole vedle sebe"). (b) Existuje dvojice strategií, kde si oba hráči polepší oproti vzájemnému ignorování. Mix: checklist — každá podoba záměrně přítomna, nebo záměrně vyloučena. | A (mix) + B (testy a, b) |
| **Z6** | Umění vyhrává, ale ne pokaždé | Zkušený hráč poráží začátečníka spolehlivě, ale ne vždy. Jak často — to je volba podle cílového publika, ne univerzální číslo. | Win-rate (heuristika vs. random) v pásmu daném publikem (hardcore: klidně >90 %; výuková hra pro SŠ: níž). | C (pásmo), B (měření) |
| **Z7** | Každá partie je jiná | Konkrétní partie (los, setup) přeje jiné strategii než minulá. Vyplácí se číst, co přišlo na stůl, a přizpůsobit se — ne hrát pořád stejný plán z domova. | Vítězná strategie se mezi losy střídá, ale při znalosti konkrétního losu je předvídatelná; přizpůsobivá politika > nejlepší pevná politika (common random numbers). | B |
| **Z8** | Hra spěje ke konci | Konec hry vyplývá ze struktury (docházející zdroje), ne z nařízeného počtu kol. Vyčkávat a jen udržovat stav se nevyplácí. | **Variantní funkce**: designér ukáže prstem na veličinu, která každým kolem monotónně klesá a je zdola omezená (balíček, nabídka, volná pole) → konec matematicky zaručen. Bez nalezené variantní funkce Z8 neplatí. Druhá půlka: čisté vyčkávání má zápornou cenu. | A |
| **Z9** | Poražený nevybírá vítěze | Hráč, který už nemůže vyhrát, nesmí svými tahy rozhodnout, kdo z ostatních vyhraje. Cílem je kingmaking **zdražit**, ne odstranit (odstranit ho pravidly nelze — viz §6). | **Counterfactual sweep**: přehraj tutéž partii přes všechny dostupné strategie hráče s P(výhra)≈0 (common random numbers); rozptyl výsledného pořadí ostatních < práh. | C → B (simulovatelné) |
| **Z10** | Náhoda před rozhodnutím | Náhoda mění situaci před rozhodnutím hráče (co přijde na trh, pořadí karet); výsledek samotné akce je jistý. Žádný hod kostkou po rozhodnutí. | Výsledek akce je při daném stavu a rozhodnutí vždy stejný; veškerá náhoda vstupuje před rozhodovací body. | A |
| **Z11** | Málo pravidel, hodně hry | Hloubka hry vzniká kombinováním mála jednoduchých pravidel, ne hromaděním výjimek typu „ale pokud X, tak Y". | Proxy-checklist (ne metrika): každé pravidlo podporuje ≥ 2 jiné zásady; výjimek minimum vůči počtu smysluplných strategií. **Z11-test (ablace, B-class):** pro každé pravidlo/prvek/parametr hry — vypni ho (nebo nahraď neutrálním výchozím chováním) a přeběhni celou sadu B-class metrik (Z1–Z9, Z12) se stejnými common random numbers jako baseline. Pokud se **žádná** metrika nezhorší, prvek je kandidát na škrt; zhorší-li se aspoň jedna, prvek je zdůvodněný — i bez subjektivního "podporuje ≥2 zásady". Na rozdíl od zbytku Z11 (checklist na papíře, Fáze 0) tenhle test potřebuje běžící simulaci, takže platí až od Fáze 1. | A (checklist) + B (ablace) |
| **Z12** | Vítěz nejistý do konce | Do pozdní fáze hry není jasné, kdo vyhraje — ani objektivně (vedoucí v polovině hry nemá výhru jistou), ani v hlavách hráčů (pořadí nelze s jistotou odečíst ze stolu). Mechanismy: brzda „sněhové koule", skryté průběžné skóre, možnost zvratu. | **Profil napětí** (Ely et al.): z Monte Carlo spočítej P(vítěz) po kolech a vykresli křivku „suspense" = očekávaný rozptyl budoucích přesvědčení o vítězi; nesmí klesnout k ~0 před poslední fází. Jedna křivka nahrazuje dílčí testy (P(vítěz \| vedoucí v polovině) je z ní odečitatelné). Vnímaná složka: tipy hráčů u stolu vs. skutečnost. | B (objektivní) + C (vnímaná) |
| **Z13** | Nic není zadarmo | Všechny akce se platí ze stejného omezeného rozpočtu. Každý tah znamená vzdát se něčeho jiného; akce „zdarma mimo rozpočet" neexistuje. | Audit akcí: každá se dá přepočítat na společnou měnu; akce bez alternativního nákladu → sloučit s jinou nebo zpoplatnit. | A |

**Mapování na čísla z pracovní diskuse:** Z1–Z6 beze změny; stará Z7 (snowball) sloučena do Z12 jako mechanismus; stará Z8→Z7, Z9→Z8, Z10→Z9, Z11→Z10, Z12→Z11, Z13→Z12, Z14→Z13.

---

## 2. Tenze mezi zásadami

Zásady nelze maximalizovat všechny najednou — instancování = volba kompromisů:

- **Z6 × Z12** — vysoký strop dovednosti tlačí lepšího hráče do úniku; Z12 chce únik brzdit. Řešení: lepší hráč smí utíkat, ale ne nevratně/čitelně.
- **Z5(ničení) × Z9** — ničivé ovlivňování je hlavní cesta, jak poražený vybírá vítěze. Concordia koupila Z9 vyloučením ničení (cena: slabší omezování v Z5). Zmírnění: útok musí být racionálně výhodný pro útočníka.
- **Z4 × Z2** — symetrické životaschopné strategie bez diferenciačního tlaku produkují remízy (failure mód „vynucená remíza").

---

## 3. Ověření: Through the Ages

| # | Plní? | Konkrétní pravidla a ukazatele | Jak přesně podporují zásadu |
|---|---|---|---|
| Z1 | ✅ | V 1. kole smí první hráč využít jen 1 civilní akci, druhý 2, další 3. Řada karet má sloty za 1/2/3 civilní akce: nové karty vstupují zprava do drahých slotů, každé kolo se posouvají doleva do levnějších a nejlevnější neprodané odpadají. | Výhoda prvního výběru se **platí akcemi navíc** — kdo si počká, koupí stejnou kartu levněji, ale riskuje, že ji vezme někdo jiný nebo vypadne z řady. Pořadí se nekompenzuje zákazem, ale cenou. |
| Z2 | ✅ | Kultura teče každé kolo z chrámů, divů a vůdců. Věda je vstupenka k vyšším techům a vládám. Vojenská síla se porovnává při událostech — karty typu „hráč s nejslabší armádou ztrácí surovinu/populaci" trestají její zanedbání. Nespokojenost: je-li nespokojených tváří víc než volných dělníků, vypukne vzpoura a **celá produkční fáze odpadá**. | Každá orientace (kultura/věda/vojenství/ekonomika) má **povinné minimum v ostatních**: čistý kulturista je terč agresí a událostí, čistý militarista nemá body, ignorant happiness přijde o výrobu. Monokultura se trestá sama, bez zákazu. |
| Z3 | ✅ | Rozpočet: 4 civilní akce (despocie), vlády ho mění (monarchie 5+2 vojenské…). Vzít kartu, postavit budovu, zvýšit populaci — vše čerpá tentýž limit. Spotřeba jídla, koroze surovin i příjem kultury se odečítají/přičítají **automaticky ve fázi produkce** podle stavu bank žetonů. | Údržba není tah — hráč na ni nesahá, jen ji svými rozhodnutími ovlivňuje. Každá skutečně provedená akce ukusuje ze vzácného rozpočtu, takže kosmetický tah by byl čistá ztráta. |
| Z4 | ✅ | Kulturní body se přičítají každé kolo (rating budov a vůdců) a na konci přes bodovací události; konečná skóre běžně ve stovkách bodů. | Průběžné sčítání v jemné granularitě → dvě identická skóre jsou statisticky téměř vyloučená. |
| Z5 | ✅ mix: ničení + soutěž | Agresivní karty (nájezd, plenění, válka) se hrají za vojenské akce a řeší **porovnáním síly** — obránce smí přidat vojenské karty z ruky. Divy, vůdci i techy v řadě jsou unikátní: vzetím zmizí ostatním. Síla armády je jen číslo relativní k sousedům. | Ničení: agrese přímo bere suroviny/populaci. Soutěž: řada karet je společná — „co vezmu, ty nemáš". Mé zbrojení nutí souseda zbrojit taky (jeho síla má hodnotu jen vůči mé). Prospěch pro druhé chybí — vědomě čistě soupeřivá hra. |
| Z6 | ⚠️ | Kombinatorika vláda × techy × vůdci × tempo akcí; jediná náhoda je pořadí karet. | Expert vyhrává téměř vždy — vědomá volba hardcore publika. Potvrzuje: pásmo Z6 je parametr publika. |
| Z7 | ✅ | Pořadí karet vstupujících do řady je náhodné; budoucí události si navíc **zakládají sami hráči z ruky** (zahraná událost jde do balíčku budoucích a odhalí jednu současnou). | Jednou přijdou agrese brzy, jindy divadla a divy — správná strategie se čte z řady, ne z příručky. Hráči navíc los částečně tvarují, takže čtení zahrnuje i soupeře. |
| Z8 | ✅ | Konec = dobrání balíčku věku III. Koroze: klesne-li zásoba modrých žetonů pod prahy, platíš suroviny navíc; spotřeba jídla roste s vyčerpáním žluté banky. | Konec je vlastnost konečného balíčku, ne pravidlo „hrajte 10 kol". Vyčkávání prodělává: čím větší civilizace stagnuje, tím víc ji žere koroze a krmení. |
| Z9 | ⚠️ | Cíl agrese/války si útočník volí libovolně. Mírní to cena: agrese stojí vojenské akce a obránce může skrytě bránit kartami z ruky. | Racionální cíl = nejslabší obrana, ne osobní msta — ale pravidlo osobní volbu nezakazuje. Ve 4 hráčích známý nedořešený problém. |
| Z10 | ✅ | Boj = součet vytištěné síly + odhalené karty; **žádné kostky nikde ve hře**. Jediná nejistota v boji jsou obranné karty v soupeřově ruce. | Veškerá náhoda vstupuje pořadím karet do řady — před rozhodnutím. Nejistota z **cizí skryté informace** není hod kostkou: dá se odhadovat počítáním karet, tedy odměňuje dovednost. |
| Z11 | ✅ | Jedna řada karet obsluhuje techy, divy, vůdce, akce i agrese; jedny banky žetonů řeší produkci, korozi i spotřebu. | Jeden mechanismus, mnoho obsahu — nové karty nepřidávají pravidla, jen hodnoty. Výjimek typu „ale pokud" je na rozsah hry minimum. |
| Z12 | ❌ | Smyčka: věda → knihovny/laboratoře → lepší vláda → **více akcí za kolo** → rychlejší všechno. Kultura vedoucího navíc přitéká každé kolo automaticky z už postavených budov. | **Známá slabina:** náskok generuje další náskok bez protitlaku; prohrávající to ví ve 2. věku a dohrává hodiny bez šance. Lekce: sněhová koule se řeší strukturou od začátku, dodatečné brzdy nefungují. |
| Z13 | ✅ | Dvě měny — civilní a vojenské akce — platí **úplně všechno** včetně vzetí karty z řady. | Neexistuje tah mimo rozpočet; i „jen si vezmu kartu" znamená nepostavit budovu. |

---

## 4. Ověření: Concordia

| # | Plní? | Konkrétní pravidla a ukazatele | Jak přesně podporují zásadu |
|---|---|---|---|
| Z1 | ✅ | Konec spustí hráč, který postaví svůj 15. dům nebo koupí poslední kartu z nabídky; vezme si kartu Concordia (+7 bodů) a **všichni ostatní odehrají ještě přesně jeden tah**. | Jiné řešení než TtA: všichni mají zaručeně stejný počet tahů, výhoda „být na tahu ve správnou chvíli" je vyplacena pevnou bodovou kompenzací spouštěči. |
| Z2 | ✅ | Každá koupená karta nese boha a boduje součinem s reálným stavem impéria: Vesta (peníze), Iuppiter (necihlová města), Saturnus (počet provincií), Mercurius (2 b. × druh vyráběného zboží), Mars (2 b. × kolonista), Minerva (specialista × města daného zboží). | Skóre = **suma součinů karta × stav**. Hráč jen s domy bez karet neboduje, hráč jen s kartami bez impéria také ne — každá strategie je pár „co kupuji × co stavím". Různé páry (expanze+Saturnus, výroba+Minerva, obchod+Mercurius…) = různé vítězné cesty vestavěné do bodování, ne do zákazů. |
| Z3 | ✅ | Tah = zahraj **přesně jednu** kartu z ruky. Vrácení zahraných karet do ruky obstarává Tribun — který sám stojí celý tah (a dává peníze za každou vrácenou kartu nad tři). Žádná fáze údržby neexistuje. | I „reset ruky" je plnohodnotné rozhodnutí o tempu (kdy si mohu dovolit kolo nebodovat?). Nula automatických povinností → každý tah je celý strategický. |
| Z4 | ✅ | Konečná skóre ~100–150 bodů složená z mnoha malých součinů. | Jemná granularita a rozdílné skladby karet činí shodu skóre vzácnou. |
| Z5 | ✅ mix: soutěž + prospěch | **Prefekt**: vyber provincii → zboží vyrobí **všichni hráči s domem v jejích městech**, aktivující bere navíc bonus provincie. **Architekt**: stavba ve městě, kde už stojí domy, stojí násobek podle jejich počtu. **Diplomat**: zkopíruje vrchní kartu odhazovacího balíčku libovolného soupeře. Nabídka karet je společná. | Prospěch pro druhé je jádro hry: soupeřův Prefekt mi vyrábí zboží zdarma; jeho zahraná karta rozšiřuje mé možnosti přes Diplomata. Soutěž: společná nabídka karet a zdražování obsazených měst. Ničení vědomě vyloučeno — nikdo nemůže sáhnout na cizí majetek. |
| Z6 | ⚠️ | Po setupu je jediná náhoda pořadí karet vstupujících do nabídky; efekty všech karet deterministické. | Expert vyhrává konzistentně — opět volba publika, ne vada. |
| Z7 | ✅ | Zboží měst se losuje žetony při setupu (jiná geografie výroby každou partii); karty osobností vstupují do nabídky v náhodném pořadí; více map (Italia/Imperium). | Kde je letos cihla a kde víno, určuje, které provincie a kteří bohové se vyplatí — plán se čte z mapy a nabídky, ne z minulé partie. |
| Z8 | ✅ | Dvě strukturální koncovky: dobrání nabídky karet, nebo 15 postavených domů jednoho hráče. | Každý Senátor (nákup karet) a Architekt (stavba) konec fyzicky přibližuje — hráči hru ukončují vlastní bodovací činností, vyčkávání konec jen daruje soupeřům. |
| Z9 | ✅ | Žádná akce nezasahuje cizí majetek. Jediný adresný vliv je Prefekt — ten ale krmí **všechny** hráče v provincii včetně sebe (a sebe bonusem nejvíc). | Poražený nemá destruktivní páku, kterou by vybral vítěze; „nakrmit soupeře" nelze cíleně jednomu. Zaplaceno slabší podobou omezování (viz Z5). |
| Z10 | ✅ | Po rozložení mapy a nabídky je každý efekt karty plně deterministický; žádné kostky, žádné tahání žetonů během hry. | Veškerá náhoda (zboží měst, pořadí karet) vstoupila před rozhodnutí; akce samotná je vždy jistota. |
| Z11 | ✅ | ~4 strany pravidel. Jedna mechanika (zahraná karta = akce teď = body na konci) nese celou hru; bohové jsou hodnoty na kartách, ne výjimky v pravidlech. | Hloubka vzniká kombinací karta × mapa × ruka, ne pravidly navíc — nová karta nikdy nepřidává pravidlo. |
| Z12 | ✅ | Body se počítají **až na konci**: skóre je rozptýlené v koupených kartách (částečně v ruce a odhazu) a stavu mapy. Průběžné počítadlo neexistuje. | Spočítat soupeře vyžaduje účetnictví přes šest bohů, které u stolu nikdo nevede → ani vedoucí nezná pořadí → žádná demoralizace, žádné dorážení lídra. Objektivní sněhová koule je slabá: majetek sám o sobě nic negeneruje — vyrábí se jen zahráním Prefekta, který krmí i ostatní. |
| Z13 | ✅ | Jediný rozpočet = ruka karet; peníze a zboží jsou jen podmínky, tempo určuje výhradně zahraná karta. | Každá karta zahraná teď chybí v ruce do Tribuna; „něco za něco" je doslova fyzická vlastnost ruky. |

---

## 5. Přenositelné lekce

1. **Zásady se plní strukturou, ne pravidly.** Všechna ✅ v obou hrách jsou emergentní vlastnosti topologie (sdílená řada, relativní síla, konečný balíček, multiplikativní bodování) — nikde pravidlo „nesmíš X".
2. **Stejná zásada, různé mechanismy.** Z1: kompenzace startu (TtA) vs. garance počtu tahů (Concordia). Z2: protitlak (TtA) vs. multiplikativní bodování (Concordia). Z12: (chybějící) brzda vs. neprůhlednost. Zásada je cíl, mechanismus je volba.
3. **Z5-prospěch a Z12 jsou nejdražší.** I špičkové hry je plní nejhůř nebo za cenu jinde. Zde je prostor pro ambici i největší riziko.
4. **Strukturální vady nelze ukalibrovat.** TtA snowball i Bertrand hotelové hry: žádná jednotlivá páka poruchu neodstranila → řešení = nová osa / redesign, ne ladění.

---

## 6. Vědecká opora

Konkrétní poznatky z vědních oborů a jejich aplikace na zásady. Řádky Z2, Z3, Z8, Z9 a Z12 jsou už promítnuty do testů v §1; ostatní jsou k dispozici pro instancování.

| # | Obor a poznatek | Aplikace na zásadu |
|---|---|---|
| Z1 | **Teorie her: Zermelova věta + argument krádeže strategie** (Nash, hra Hex) — v konečné symetrické hře s úplnou informací má typicky první hráč neprohrávající strategii. **Pie rule / swap**: druhý hráč smí převzít pozici prvního. | Poziční výhoda je matematický default, ne anomálie — musí se aktivně zaplatit. Nejrobustnější kompenzace = nechat výhodu **ocenit hráči samotnými** (swap, aukce o pozici) místo odhadu designéra. Simulačně měřit hodnotu pozice v bodech, ne jen win-rate → kompenzaci lze kalibrovat. |
| Z2 | **Evoluční teorie her: cyklická dominance** (Sinervo & Lively — kámen-nůžky-papír u ještěrek) — rozmanitost přežívá dlouhodobě jen v cyklu A>B>C>A. **Exploiter trénink** (DeepMind AlphaStar league) — rovnováha se ověřuje aktivním hledáním protistrategie. | → test Z2: požadavek cyklu dominance délky ≥ 3 v matici + exploiter test proti rovnovážné směsi. |
| Z3 | **Statistika/inženýrství: globální citlivostní analýza, Sobolovy indexy** — rozklad rozptylu výsledku na příspěvky jednotlivých vstupů; standardní hotová metodika. | → test Z3: kosmetická volba = rozhodovací bod se Sobolovým indexem ≈ 0. |
| Z4 | **Pravděpodobnost: kolizní pravděpodobnost (narozeninový paradox)** — P(shody) roste kvadraticky s počtem hráčů, klesá s jemností škály. | Ex-ante pravidlo palce bez simulace: počet dosažitelných hodnot skóre >> (počet hráčů)². TtA i Concordia plní stovkami bodů. |
| Z5 | **Ekonomie: externality** (ničení = negativní, prospěch = pozitivní, soutěž = rivalitní statek); **Ostrom** — podmínky nekolapsu sdíleného zdroje; **Shapleyho hodnota** — příspěvek spolupráce. | Mix Z5 = vědomý návrh struktury externalit. Test 5b zpřesnit: prospěch dvojice = výplata spolupráce − součet sólo výplat (Shapley). Ostromové podmínky = checklist pro sdílené zdroje (monitoring, trest za přetěžování). |
| Z6 | **Mauboussin: skill-luck kontinuum** (*The Success Equation*) — míra dovednosti = jak rychle se rozdíl hráčů projeví přes více partií; **Elo/TrueSkill** — rychlost konvergence ratingu. | Dvě páky místo jedné: win-rate na partii (naděje slabšího) × počet partií do spolehlivého určení lepšího (dovednost se pozná). Výuková hra: nízký win-rate na partii, malé N na sérii. |
| Z7 | **Kauffman: NK model fitness krajin** — členitost krajiny určuje počet lokálních optim; **ML: overfitting** — pevná strategie = model přeučený na jeden los. | Los tvaruje krajinu: každý los jiné optimum, ale krajina nesmí být plochá (jedno globální optimum = dominance) ani chaotická (optima nečitelná = rozhoduje los, ne hráč). Adaptivní hráč = generalizující model. |
| Z8 | **Verifikace programů: variantní (ranking) funkce** — důkaz terminace = veličina monotónně klesající a zdola omezená. **Ekonomie: war of attrition** — čekání je rovnováha, pokud nic nestojí. | → test Z8: povinnost ukázat variantní funkci + záporná cena vyčkávání. |
| Z9 | **Social choice: Gibbard–Satterthwaite** — každý netriviální systém agregace je manipulovatelný. **Kauzální inference: counterfactual** — vliv se měří přehráním alternativ. | Teoretická úleva: kingmaking nelze odstranit, jen zdražit — cíl zásady je cena, ne nemožnost. → test Z9: counterfactual sweep. |
| Z10 | **Extenzivní forma her: chance nodes vs. information sets** — formální rozdíl náhody a skryté informace. **Game design: input vs. output randomness. Psychologie: atribuční teorie** (self-serving bias — prohru připisujeme smůle). | Skrytá informace (obranné karty TtA) ≠ náhoda: dá se odhadovat, odměňuje dovednost. Pedagogicky klíčové: output randomness umožňuje připsat prohru kostce → **sabotuje učení**; input randomness nutí číst situaci → učí. Pro výukové hry (Mandate, hotel) je Z10 tvrdší požadavek než pro zábavní. |
| Z11 | **Výpočetní složitost**: Go/Hex jsou z hrstky pravidel PSPACE/EXPTIME-těžké; Game of Life je Turing-kompletní ze 4 pravidel. **Kolmogorovská složitost** — poměr délky popisu a bohatosti chování. | Jednoduchá pravidla hloubku negarantují, ale nevylučují — strop neexistuje, „málo pravidel" není omluva pro mělkost. Hrubá spočitatelná proxy: log(stavový prostor) / délka pravidel. |
| Z12 | **Ely, Frankel, Kamenica: „Suspense and Surprise"** (J. of Political Economy 2015) — napětí = očekávaný rozptyl budoucích přesvědčení o výsledku, překvapení = skok přesvědčení; optimální dramaturgie má matematické řešení. **Sportovní analytika: win probability modely.** | → test Z12: profil napětí z Monte Carlo P(vítěz) po kolech. Navíc dramaturgický nástroj: tvar křivky lze designovat (kdy má hra gradovat). |
| Z13 | **Lineární programování / mikroekonomie: stínová cena** — hodnota vzácného rozpočtu = mezní výnos jeho uvolnění o jednotku. | Audit zpřesnit simulací: změř stínovou cenu rozpočtu (hodnota +1 akce). Akce s výnosem pod stínovou cenou se racionálně nikdy nehraje = mrtvá volba. Propojuje Z13 se Z3 — kosmetičnost měřitelná oběma směry. |

---

## 7. Postup použití při návrhu hry

### Fáze 0 — papír (třída A jako design constraints)

- Pojmenuj **jednotnou měnu rozhodování** (Z13).
- Ukaž prstem na **strukturální konec hry** (Z8).
- Rozhodni **mix vzájemného ovlivňování** ničení/soutěž/prospěch (Z5) — vědomě, s vědomím tenze Z5×Z9.
- Umísti veškerou náhodu **před rozhodovací body** (Z10).
- Projdi každé pravidlo otázkou „kterou zásadu nese?" — pravidlo nesoucí nic je kandidát na škrt (Z11).

### Fáze 1 — minimální engine (třída B, jádro)

První prototyp = **nejmenší systém, na kterém lze měřit Z2**: rozpočet akcí + sdílený zdroj + bodovací funkce + 2 hráči s pevnými strategiemi. Nic víc. Měř Z2, Z4, Z1; Z7 jakmile je v enginu los.

### Fáze 2 — interakce

Přidej prostorovost/mapu → měř Z5a (závislost výplaty na soupeři), Z5b (kladně-sumové páry), plný Z7, skutečnou složku Z12.

### Fáze 3 — stůl (třída C)

Z6-pásmo, Z12-vnímaná, Z3-praxe, Z9. Dřív nemá smysl — playtest rozbité rovnováhy měří jen frustraci.

### Diagnostika: jak najít vlastnost odpovědnou za porušení zásady

1. **Parameter sweep nejdřív.** Přejeď každou páku samostatně přes rozsah. Žádná jednotlivá páka metriku nepřenese přes práh → porucha je **strukturální, ne kalibrační** → návrat do fáze 0. (Precedens: hotelový Bertrand — chaos, poptávka, fix ani škála slevu neodstranily.)
2. **Ablace mechanik.** Vypni/neutralizuj jednu mechaniku, přepočítej metriku se common random numbers. Zlepšení → mechanika je spolupachatel. Funguje i obráceně pro izolovaný test kandidátní opravy.
3. **Trasování vítězných trajektorií.** U dominance (Z2) či snowballu (Z12) vypiš, který zdroj/smyčku vítěz čerpá nadproporčně → hledáš pozitivní zpětnou smyčku bez protitlaku (Machinations). Oprava míří na smyčku, ne na symptom.
4. **Degenerační test remíz (Z4):** remízy rostou se symetrií strategií → chybí diferenciační tlak; rostou s délkou hry → bodovací funkce saturuje.

### Iterační smyčka

Změna → sweep/ablace → strukturální porucha? → fáze 0 (redesign) / jinak kalibrace → **znovu měř všechny zásady třídy B** (opravy se vzájemně rozbíjejí — viz §2).

---

## 8. Otevřené body

1. **Prahy neinstancované** (ε, X, K, Y, δ, p, pásma Z6 a tvar profilu napětí Z12) — instancovat per hra; pro Mandate a hotelovou hru zvlášť.
2. **Test Z9 (kingmaking)** — vyřešeno counterfactual sweepem (§6); zbývá jen zvolit práh rozptylu.
3. **Test Z11 (emergence)** — proxy-checklist; kolmogorovská proxy (§6) je spočitatelná, ale hrubá; smířit se, nebo najít lepší operacionalizaci.
4. **Třetí kontrastní vzorek** (Root — asymetrie, Diplomacy — čistá interakce) pro pokrytí extrémů Z5/Z9 — zatím neprovedeno.
5. **Vztah k failure módům** (chaos / dominantní strategie / vynucená remíza) mapuje na Z6 / Z2 / Z4 — držet jako rychlou diagnostickou zkratku.
