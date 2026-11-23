Oikoluku v0.4.1 (paikallinen Voikko-oikoluku)

Uutta:
- Oikeinkirjoituksen ja yhdyssanojen tarkistus erillisillä painikkeilla.
- Yhdyssanoissa testattu alustava suodatus: ensimmäisen sanan analyysien
  ollessa kaikki genetiivejä tai adjektiivisia, ehdotus jätetään pois.
- Päällekkäiset yhdyssanaehdotukset säilyvät käyttäjän valittavina.
- Korjauksen jälkeen suoritetaan uudelleen sama tarkistustapa.

Windows: Voikko DLL oletuksena C:/Voikko ja sanasto C:/Voikko/dict.
Tarvittaessa määritä VOIKKO_DLL_PATH ja VOIKKO_DICTIONARY_PATH.
Asenna requirements.txt ja libvoikko sekä käynnistä python app.py.
Avaa http://127.0.0.1:5000

Huom: yhdyssanaehdotukset ovat epävarmoja. Suodatus on testattu vain
rajallisella 21 lauseen aineistolla, eikä sitä tule tulkita yleiseksi
tarkkuusarvioksi. Teksti käsitellään paikallisesti.


v0.4.2: Yhdyssanaehdotukset ryhmitellaan paallekkaisten merkkialueiden mukaan.
Pisinta ehdotusta naytetaan ensin, mutta se ei ole automaattisesti oikea.
Muut vaihtoehdot saa auki ryhman alta. Kaikki ehdotukset sailyvat.
Mukana on viimeisin kokeiltu compound_detector.py; ei uusia riippuvuuksia.

v0.4.3: Paallekkaiset ehdotukset nakyvat kaikki samassa ryhmassa
ilman automaattisesti valittua paaehdotusta. Alleviivatun
paallekkaisen kohdan napsautus vie ryhman vaihtoehtoihin.
Tunnistuslogiikka ja API ennallaan.
