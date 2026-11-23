
from libvoikko import Voikko

Voikko.setLibrarySearchPath("C:/Voikko")

words = [
    "kirjoitusvirhe",
    "työpöydällä",
    "kahvipapuja",
    "sähköauto",
    "käyttöliittymän",
    "autoon",
    "tarkistinkäyttö",
    "omakoti",
    "tietokone",
    "kirja",
]

voikko = Voikko("fi", "C:/Voikko/dict")

try:
    for word in words:
        print(f"\nSANA: {word}")

        analyses = voikko.analyze(word)

        if not analyses:
            print("Ei analyysiä.")
            continue

        for analysis in analyses:
            print(f"  {dict(analysis)}")

finally:
    voikko.terminate()
