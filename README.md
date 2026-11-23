# Oikoluku – Voikko

Paikallinen suomen kielen oikeinkirjoituksen ja mahdollisten yhdyssanavirheiden tarkistin. Sovellus käyttää Pythonia, Flaskia ja Voikkoa, ja sitä käytetään selaimessa omalla tietokoneella. Tarkistettavaa tekstiä ei lähetetä ulkoiseen kielentarkistuspalveluun.

## Ominaisuudet

- **Oikeinkirjoitustarkistus:** näyttää tuntemattomat tai virheellisiksi tulkitut sanat ja enintään viisi Voikon korjausehdotusta sanaa kohti.
- **Mahdolliset yhdyssanat:** etsii kahdesta tai kolmesta erilleen kirjoitetusta sanasta muodostuvia mahdollisia yhdyssanoja. Päällekkäiset ehdotukset esitetään samassa tarkastelukohdassa ilman automaattista ensisijaisuutta.
- **Korjaaminen selaimessa:** käyttäjä voi valita korjausehdotuksen, ohittaa ehdotuksen ja kopioida käsitellyn tekstin. Korjauksen jälkeen teksti tarkistetaan uudelleen.
- **Paikallinen käsittely:** Flask-palvelin kuuntelee osoitteessa `127.0.0.1:5000`.

Yhdyssanaehdotukset ovat **mahdollisia** korjauksia, eivät varmoja virheitä. Voikko ei tässä toteutuksessa arvioi koko lauseen merkitystä.

## Vaatimukset

- Windows ja Python 3
- Projektin `requirements.txt`-tiedostossa määritellyt Python-riippuvuudet
- Voikon natiivikirjasto (DLL), Python-sidonta `libvoikko` ja suomen kielen sanasto

Voikon natiivikirjasto ja sanasto asennetaan **erilleen projektista**. Pelkkä Python-paketin asennus ei välttämättä riitä.

Voikon lähteet ja ohjeet:
- https://voikko.puimula.org/
- https://github.com/voikko/corevoikko

Varmista, että Voikon DLL:n arkkitehtuuri (esim. 64-bittinen) vastaa Python-asennusta.

## Asennus Windowsissa

1. Avaa PowerShell projektin juurikansiossa, jossa on `app.py`.
2. Luo virtuaaliympäristö:

   ```powershell
   py -m venv .venv
   ```

3. Asenna projektin riippuvuudet:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Asenna Voikon natiivikirjasto ja suomen kielen sanasto erikseen. Nykyisen kokoonpanon oletushakemistot ovat:

   ```text
   C:\Voikko\libvoikko-1.dll
   C:\Voikko\dict\5\
   ```

   Sanasto on siis hakemiston `C:\Voikko\dict` alla. Jos käytät muita polkuja, määritä ympäristömuuttujat ennen sovelluksen käynnistämistä:

   ```powershell
   $env:VOIKKO_DLL_PATH = "C:\Voikko"
   $env:VOIKKO_DICTIONARY_PATH = "C:\Voikko\dict"
   ```

   Muuttujia ei tarvitse asettaa, jos Voikko on yllä mainituissa oletushakemistoissa.

## Käynnistys

Käynnistä sovellus projektin juurikansiosta:

```powershell
.\.venv\Scripts\python.exe app.py
```

Avaa selaimessa http://127.0.0.1:5000. Pysäytä palvelin PowerShellissä näppäinyhdistelmällä **Ctrl+C**.

## Testaus

Projektissa on 36 automaattista testiä, jotka on ajettu läpi kehitysympäristössä. Testit kattavat muun muassa oikeinkirjoituksen käsittelylogiikkaa, yhdyssanojen ehdottamista, Flask-API:n syötevalidointia sekä virhe- ja tietoturvatilanteita.

Asenna tarvittaessa `pytest` virtuaaliympäristöön:

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
```

Suorita kaikki automaattiset testit projektin juurikansiosta:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Testit käyttävät Voikon testikorviketta. Ne eivät mittaa oikean Voikon sanaston tarkkuutta eivätkä korvaa selaimessa tehtävää toiminnallista testausta.

## Käyttörajat ja tietoturva

- Flask-palvelin kuuntelee vain paikallisessa `127.0.0.1`-osoitteessa ja kehityksen debug-tila on pois käytöstä.
- Tarkistettavan tekstin enimmäispituus on **20 000 merkkiä**.
- HTTP-pyynnön enimmäiskoko on **100 KiB**; liian suuri pyyntö hylätään.
- API validoi syötteen ja tarkistustavan; Voikon odottamattomat virheet käsitellään hallitusti.
- Sovellus ei vaadi käyttäjätiliä eikä käytä ulkoista tekstintarkistuspalvelua.

**Älä julkaise Flaskin kehityspalvelinta sellaisenaan internetiin.** Paikallisuus ei yksin poista kaikkia riskejä: selaimen, muiden paikallisten prosessien ja mahdollisten lisäosien tietoturva vaikuttaa myös kokonaisuuteen.

## Tunnetut rajoitukset

- Oikeinkirjoitustarkistus käsittelee sanoja pääasiassa yksitellen eikä tee kattavaa kielioppitarkistusta.
- Yhdyssanatunnistin käyttää sanaston analyysiä eikä ymmärrä lauseyhteyttä. Se voi ehdottaa myös virheellisiä yhdistämisiä tai jättää oikeita yhdyssanavirheitä löytämättä.
- Erisnimet, harvinaiset termit ja vieraskieliset sanat voivat näkyä oikeinkirjoitusvirheinä.
- Välimerkkejä ei tarkisteta erillisinä kirjoitusvirheinä, eikä yhdyssanoja yhdistetä välimerkkien tai rivinvaihtojen yli.
- Sovellus ehdottaa korjauksia, mutta käyttäjä päättää niistä itse. Korjauksia ei tehdä automaattisesti ilman käyttäjän valintaa.

## Teknologiat

Python · Flask · Voikko / libvoikko · HTML · CSS · JavaScript · pytest

## Projektin tila

Paikallisesti toimiva kehitysversio, jossa on oikeinkirjoitus- ja yhdyssanatarkistus sekä 36 läpäistyä automaattista testiä. Aiemman README:n versionumero `0.1` oli vanhentunut; versionhallinnan tagi voidaan vahvistaa erikseen, kun nykyinen tila on tallennettu Gitillä.
