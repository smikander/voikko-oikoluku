# Laajennetut automaattiset testit

Tämä päivitys sisältää vain `tests/`-kansion sekä tämän ohjeen. Älä korvaa sovelluksen muita tiedostoja.

## Asennus

Kopioi ZIP-paketin `tests`-kansio Oikoluku-projektin juureen ja hyväksy vanhojen testitiedostojen korvaaminen. Sovelluksen `app.py`, `compound_detector.py`, `static/` ja `templates/` jäävät koskemattomiksi.

Projektin juuresta PowerShellissä:

    python -m pip install -r requirements.txt
    python -m pip install pytest
    python -m pytest -q tests

Testit käyttävät FakeVoikko-korviketta eivätkä tarvitse paikallista Voikko-DLL:ää. Ne eivät mittaa oikean suomen sanaston tunnistustarkkuutta.

Jos testejä epäonnistuu, lähetä koko pytest-tuloste ennen kuin muutat sovelluksen lähdekoodia.
