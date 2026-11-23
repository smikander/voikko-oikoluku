# Automaattiset testit (v0.4.3)

Testit eivät muuta sovelluksen toimintaa. Ne käyttävät testikorviketta (FakeVoikko), joten ne eivät tarvitse Windowsin Voikko-DLL:ää tai sanastoa. Tämä tarkistaa sovelluksen logiikan ja API:n, ei varsinaisen Voikko-sanaston laatua.

## Windows / PowerShell

Avaa terminaali projektin juurikansioon ja aktivoi projektin virtuaaliympäristö, jos käytät sellaista.

    python -m pip install -r requirements.txt
    python -m pip install pytest
    python -m pytest -q tests

Jos komento `python` ei toimi, käytä `py -m pip ...` ja `py -m pytest ...`.

## Mitä testataan?

- Viiden tarkoituksellisen kirjoitusvirheen havaitseminen ja tekstikohtien sijainnit
- Kaksi- ja kolmiosaisten yhdyssanojen muodostus sekä päällekkäiset ehdotukset
- Välimerkkien, rivinvaihtojen ja sanaluokkasuodatuksen käsittely
- Flaskin sivu, tarkistustilat, JSON-validointi, pituusraja ja virhetilanteet
- Voikko-olion vapautus onnistuneen API-kutsun jälkeen

Huom: selainkäyttöliittymän klikkauksia, Voikon oikeaa sanastoa ja Windowsin DLL-asennusta nämä testit eivät testaa. Ne kannattaa edelleen varmistaa manuaalisesti.
