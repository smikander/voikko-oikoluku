
import re
from libvoikko import Voikko

Voikko.setLibrarySearchPath("C:/Voikko")

voikko = Voikko("fi", "C:/Voikko/dict")

sentences = [
    "Tekstissä on kirjoitus virhe.",
    "Työ pöydällä on tietokone.",
    "Ostin kaupasta kahvi papuja.",
    "Sähkö auto on latauksessa.",
    "Tarkistin käyttö liittymän.",
    "Tämä on hyvä kirja.",
    "Minulla on oma koti.",
    "Kissa istuu pöydällä.",
]

word_pattern = re.compile(r"[^\W\d_]+", re.UNICODE)

try:
    for sentence in sentences:
        print(f"\nLAUSE: {sentence}")

        words = word_pattern.findall(sentence)
        candidates = []

        for first, second in zip(words, words[1:]):
            combined = first + second

            if voikko.spell(combined):
                candidates.append(
                    f"{first} + {second} -> {combined}"
                )

        if candidates:
            for candidate in candidates:
                print(f"Mahdollinen yhdyssana: {candidate}")
        else:
            print("Ei yhdyssanaehdotuksia.")

finally:
    voikko.terminate()
