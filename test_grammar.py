
from libvoikko import Voikko

# Voikon sijainnit Windowsissa
Voikko.setLibrarySearchPath("C:/Voikko")

# Testattavat lauseet
sentences = [
    "Työ pöydällä on kannettava tietokone.",
    "Huomasin käyttö liittymässä kirjoitus virheen.",
    "Ostin kaupasta kahvi papuja.",
    "Sähkö auto on lataus pisteellä.",
    "Tämä on oikein kirjoitettu lause.",
    "Näppäinmistö on rikki.",
]

voikko = Voikko("fi", "C:/Voikko/dict")

try:
    for sentence in sentences:
        print(f"\nLAUSE: {sentence}")

        errors = voikko.grammarErrors(
            sentence,
            "fi"
        )

        if not errors:
            print("Ei kielioppivirheitä.")
            continue

        for error in errors:
            print(f"Virhekoodi: {error.errorCode}")
            print(f"Alkukohta: {error.startPos}")
            print(f"Pituus: {error.errorLen}")
            print(f"Ehdotukset: {error.suggestions}")

finally:
    voikko.terminate()
