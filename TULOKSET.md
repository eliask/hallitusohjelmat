# Hallitusohjelmien kielianalyysi: Tulokset

Tietokoneanalyysi kaikkien Suomen hallitusohjelmien (1917–2023) kielellisestä rakenteesta. Aineisto kattaa 77 hallitusohjelmaa ja noin 230 000 sanetta. Analyysi perustuu [libvoikko](https://voikko.puimula.org/)-morfologiajäsentimeen, joka tunnistaa suomen kielen sanaluokat, taivutusmuodot ja persoonat koneellisesti.

Kaikki luvut ovat toistettavissa lähdekoodista: ks. [README](README.md).

---

## 1. Passiivin räjähdys

Passiivimuodon (voikon PERSON=4: *selvitetään*, *kehitetään*, *edistetään*) osuus kaikista verbeistä nousi 5 prosentista 35 prosenttiin.

![Passiivimuoto hallitusohjelmissa](figures/passive_voice.png)

Jyrkin hyppäys tapahtui 1945–1965 (11 %) ja 1966–1982 (26 %) aikakausien välillä. Tämä ei ole asteittaista liukumaa vaan rakenteellinen murros: hallitusohjelmat siirtyivät nimetyistä toimijoista ("hallitus kehittää") toimijattomaan muotoon ("kehitetään").

Passiivin käytön ennätys: Sorsa 1972 (47 %).

---

## 2. Hallituksen katoaminen lauseista

Lauseet, jotka alkavat muodolla "Hallitus [verbi]" (hallitus nimettynä toimijana), vähenivät 19 prosentista 4 prosenttiin. Samaan aikaan passiivialkuiset lauseet ("Selvitetään...", "Edistetään...") nousivat nollasta 13 prosenttiin. Risteämiskohta on noin vuonna 1995.

![Lauseenaloitusmallit](figures/hallitus_passive_crossover.png)

Ennen vuotta 1995 hallitusohjelma kertoi, mitä *hallitus* tekee. Sen jälkeen se kertoo, mitä *tehdään* — ilman tekijää.

Poikkeukset: Aho 1991 (lama pakotti toimijuuden takaisin: 17 % hallitus-alkuisia) ja Sipilä 2015 (toimitusjohtajamalli: 0 kpl "selvitetään mahdollisuudet").

---

## 3. Suuri verbivaihto

Aktiiviset sitoutumisverbit (*ryhtyä*, *vaatia*, *tahtoa*, *toivoa*) korvautuivat passiivisilla prosessiverbeillä (*varmistaa*, *arvioida*, *mahdollistaa*, *hyödyntää*). Kyse ei ole entropiasta vaan täsmällisestä sanastonvaihdosta.

![Suuri verbivaihto](figures/verb_replacement.png)

Vasemmalla kuolevat verbit: *tulla* (hallitusohjelmamuodossa "hallitus tulee tekemään") romahti 108:sta 18:aan per 10 000 sanetta. *Tahtoa* katosi kokonaan.

Oikealla nousevat verbit: *varmistaa* nousi nollasta 32:een per 10 000. Nämä verbit kuulostavat aktiivisilta mutta eivät sido puhujaa mihinkään konkreettiseen tulokseen.

---

## 4. 50-kertainen sitoutumisromahdus

Kun hallitus nimeää itsensä toimijaksi ("Hallitus [verbi]"), sitoutumisverbit (*pyrkiä*, *ryhtyä*, *tahtoa*) romahtivat 54 prosentista 3 prosenttiin seuraavista verbeistä. Samalla hallitus nimeää itsensä 3 kertaa harvemmin. Yhdessä: **noin 50 kertaa vähemmän sitoumuslauseita per tekstiyksikkö.**

![Sitoutumisromahdus](figures/commitment_collapse.png)

**Vasemmalla:** Mitä verbiä seuraa "hallitusta"? Vuosina 1945–65 vastaus oli "pyrkii", "ryhtyy", "tahtoo" (54 %). Vuosina 2015–23 vastaus on "edistää", "selvittää", "varmistaa" (3 %).

**Oikealla:** Kuinka usein hallitus ylipäätään nimeää itsensä? 236 kertaa per 10 000 sanetta (1945–65) → 84 kertaa (2015–23).

Kertoimena: 236 × 54 % = **127 sitoumusta per 10 000 sanetta** (1945–65) vs. 84 × 3 % = **2,5 sitoumusta** (2015–23).

---

## 5. Kokonaissitoutumisindeksi

Seitsemän itsenäisen signaalin yhdistelmä: passiivin osuus, hallitus-aktiivisuus, passiivialoitukset, *selvittää*-frekvenssi, *tulla*-frekvenssi, *pyrkiä*-frekvenssi ja *toteuttaa*-frekvenssi. Z-pisteiden yhdistelmä, jossa positiivinen = enemmän sitoutumista.

![Sitoutumisindeksi](figures/commitment_index.png)

Indeksi vahvistaa, että kaikki signaalit osoittavat samaan suuntaan. Romahdus tapahtui 1966–1994 ja vakiintui sen jälkeen. Yksilöpoikkeamat: Sorsa 1972 on passiiviaan kaikkien aikojen ennätys (-1,52), Aho 1991 palasi lyhyesti kohti sitoutumista.

---

## 6. Passiivi politiikka-alueittain

Osiokohtainen analyysi paljastaa, että passiivin käyttö vaihtelee voimakkaasti *yhden ja saman* hallitusohjelman sisällä. Koulutus- ja ympäristöosiot ovat passiivisimpia (40–53 %), ulko- ja talouspolitiikka aktiivisimpia.

![Passiivi politiikka-alueittain](figures/passive_by_domain.png)

Alla lämpökartta, jossa jokainen sarake on yksi hallitusohjelma ja jokainen rivi yksi politiikka-alue. Väri kertoo passiivin osuuden: punainen = korkea passiivi, sininen = matala.

![Lämpökartta: politiikka-alue × hallitusohjelma](figures/domain_era_heatmap.png)

Huomionarvoista: KOULUTUS on johdonmukaisesti passiivisin alue lähes jokaisessa hallitusohjelmassa. ULKO vaihtelee eniten (3 % Lipponen II → 37 % Marin).

---

## 7. Normatiivisten adjektiivien kuolema

Hallitusohjelmat lakkasivat ilmaisemasta arvostuksia. *Tärkeä* putosi 45,8:sta 9,2:een per 10 000 sanetta. *Välttämätön* putosi 24,5:stä 1,8:aan. *Tarpeellinen* putosi 19,6:sta 1,6:een. Nämä adjektiivit sitovat puhujan prioriteetteihin — ne kertovat, mikä on tärkeämpää kuin jokin muu.

![Normatiivisten adjektiivien kuolema](figures/adjective_death.png)

**Vasemmalla** kuolevat normatiiviset adjektiivit. **Oikealla** nousevat brändiadjektiivit: *kestävä*, *digitaalinen*, *ekologinen*, *uusi*. Nämä kuvailevat prosessia ilman priorisointia — kaikki on yhtä "kestävää" ja "digitaalista" eikä mikään ole toista "tärkeämpää".

---

## 8. Lykkäysilmaisut

"Selvitetään mahdollisuudet" on nykyaikaisten hallitusohjelmien yleisin politiikkakaava. Vuosina 2015–2023 se esiintyi 108 kertaa. Selvityssilmukan rakenne: *selvitetään* (ei tekijää) + *mahdollisuudet* (ei sitoumusta tulokseen) = toiminnan vaikutelma ilman toimintaa.

![Lykkäysilmaisut](figures/escape_patterns.png)

Neljä yleisintä lykkäyskaavaa:
- **"selvitetään mahdollisuudet"** — yleisin, räjähti 2000-luvulla
- **"selvitetään [ja] [verbi]"** — harvinainen, mutta kun sitä seuraa toimintaverbi, toteutumistodennäköisyys on korkeampi
- **"asetetaan työryhmä"** — delegointi ilman aikataulua
- **"tavoitteena on"** — tavoite ilman toimijaa, mekanismia tai aikarajaa

---

## Kolmikerroksinen depersonalisaatio

Kaikki löydökset muodostavat yhtenäisen rakenteen:

1. **Toimijan poisto** (passiivi): *Hallitus kehittää* → *Kehitetään* — kuka kehittää? Ei määritelty.
2. **Toiminnan poisto** (nominalisaatio): *Valvotaan* → *valvonta* — ei enää edes toimintaa, vaan hallinnollinen kategoria.
3. **Prosessi ilman tuotosta** (zombiverbit): *Selvitetään* / *Edistetään* — toiminta joka ei koskaan tuota tulosta.

Varhaiset hallitusohjelmat käyttivät muotoa: **nimetty toimija + konkreettinen verbi + konkreettinen kohde**. Nykyohjelmat käyttävät kaikkia kolmea kerrosta yhtä aikaa.

---

## Poikkeukset

**Aho 1991 (lama):** Kriisi pakotti toimijuuden takaisin. 2 % passiivialoituksia (vs. 13 % moderni keskiarvo), 17 % hallitus-aktiivisia. Mutta dokumenttitason mittarit (passiivin kokonaisosuus, selvittää-frekvenssi) ovat silti korkeita — palautuminen näkyy **sävyssä**, ei massassa.

**Sipilä 2015 (toimitusjohtajamalli):** Syvin rakenteellinen poikkeama. Nolla "selvitetään mahdollisuudet" -ilmausta. 36,5/10k kieltolauseita (sitoutuminen punaisilla linjoilla: "kokonaisveroaste *ei* nouse"). Ei kestänyt — Rinne palautti byrokraattisen mallin välittömästi.

**Orpo 2023:** Hybridi. Enemmän hallitus-aktiivisuutta kuin Marin (7 % vs. 2 %), mutta myös enemmän selvitetään-ilmaisuja kuin mikään muu hallitusohjelma (8,1/10k). Pidempi dokumentti sisältää enemmän kaikkea.

---

## Metodologia

- **Aineisto:** 77 hallitusohjelman kokotekstit, lähde: [valtioneuvosto.fi](https://valtioneuvosto.fi/hallitusohjelmat)
- **Morfologia:** libvoikko, ensimmäinen analyysi moniselitteisille muodoille
- **Normalisointi:** Kaikki frekvenssit per 10 000 sanetta aikakausien vertailtavuuden vuoksi
- **Aikakaudet:** 1917–1944, 1945–1965, 1966–1982, 1983–1994, 1995–2014, 2015–2023
- **Passiivi:** Voikon `PERSON=4` (suomen impersonaalinen passiivi)
- **Poissuljetut:** Hallitukset 71 (Kiviniemi 2010) ja 73 (Stubb 2014) ovat kesken kauden pääministerivaihdoksia ilman uutta hallitusohjelmaa

### Rajoitukset

- Voikon ensimmäinen analyysi moniselitteisille muodoille (*kestävä* = adjektiivi tai *kestää*-verbin partisiippi)
- Yhdyssanat voivat jakautua virheellisesti
- Vanha suomen oikeinkirjoitus (ennen 1940) voi sekoittaa jäsennintä
- Kontekstiton: *vahvistaa* = "strengthen" tai "confirm/ratify" — voikko ei erota
- Ennen 1945 ohjelmat ovat lyhyitä (100–1000 sanetta); pienten otosten ongelmat ovat todellisia
- Rinne (2019) ja Marin (2019) jakavat saman hallitusohjelman; molemmat ovat mukana

---

Lähdekoodi ja data: [GitHub](https://github.com/eliask/hallitusohjelmat) | Lisenssi: ISC
