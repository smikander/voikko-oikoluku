# Oikoluku – Voikko (versio 0.1)

Paikallinen suomen kielen oikeinkirjoituksen tarkistin. Flask-käyttöliittymä ja Voikko-kielentarkistus. Kaikki tarkistettava teksti käsitellään omalla koneella.

## Asennus Windowsissa

1. Asenna Python 3 (jos ei vielä asennettu).
2. Pura projektin ZIP-tiedosto ja avaa PowerShell puretussa `voikko-oikoluku`-kansiossa.
3. Luo virtuaaliympäristö: `py -m venv .venv`
4. Asenna riippuvuudet: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
5. Asenna lisäksi **Voikon Windows-natiivikirjasto ja suomen kielen sanasto** Voikon virallisista asennusohjeista. Pelkkä `pip install libvoikko` ei välttämättä riitä: Voikko tarvitsee myös DLL-kirjaston ja sanaston. Ohjeet: https://voikko.puimula.org/ ja https://github.com/voikko/corevoikko . Varmista, että DLL:n arkkitehtuuri vastaa Pythonia (yleensä 64-bit). Voikon asennustapa vaihtelee julkaisun mukaan.
6. Käynnistä: `.\.venv\Scripts\python.exe app.py`
7. Avaa selaimessa: http://127.0.0.1:5000
8. Sulje palvelin PowerShellissä painamalla Ctrl+C.

Jos Voikon sanasto on asennettu muuhun kuin oletussijaintiin, aseta ympäristömuuttuja `VOIKKO_DICTIONARY_PATH` osoittamaan sanastohakemistoon ennen käynnistystä.

## Testit

` .\.venv\Scripts\python.exe -m unittest discover -s tests -v `

Testit käyttävät testikorviketta, joten ne eivät mittaa oikean Voikon kielentarkistuksen tarkkuutta.

## Rajaukset

- Tarkistaa sanoja yksitellen, ei kielioppia eikä lauseyhteyksiä.
- Välimerkit eivät ole erillisiä tarkistuskohteita.
- Tuntemattomat erisnimet voivat näkyä virheinä.
- Ensimmäinen versio ei korjaa tekstiä automaattisesti.
- Kehityspalvelin kuuntelee vain paikallisosoitteessa 127.0.0.1. Älä julkaise sitä suoraan internetiin.
