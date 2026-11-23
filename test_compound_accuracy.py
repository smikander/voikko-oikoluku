"""Compare baseline compound detection against conservative morphology filters.
Run on Windows with the same local Voikko installation as Oikoluku.
Does not change the application.
"""
import os
import re
from libvoikko import Voikko

WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)

# Each case is (text, expected candidate(s)). Empty tuple means no suggestion desired.
CASES = [
    ("Tekstissä on kirjoitus virhe.", ("kirjoitus virhe",)),
    ("Sähkö auto on latauksessa.", ("Sähkö auto",)),
    ("Luin sähkö posti viestit aamulla.", ("sähkö posti viestit",)),
    ("Tarkistin käyttö liittymän asetukset.", ("käyttö liittymän",)),
    ("Kirjoitin ohjelmisto kehitys suunnitelman.", ("ohjelmisto kehitys suunnitelman",)),
    ("Tieto kone ohjelma toimii hyvin.", ("Tieto kone ohjelma",)),
    ("Ostin kaupasta kahvi papuja.", ("kahvi papuja",)),
    ("Työ pöydällä on tietokone.", ("Työ pöydällä",)),
    ("Käyttö oikeudet pitää tarkistaa.", ("Käyttö oikeudet",)),
    ("Ohjelmistokehitys on tärkeää.", ()),
    ("Käyttöliittymien toteutus on sujuvaa.", ()),
    ("Verkkokauppojen kehittäminen ja ylläpito jatkuu.", ()),
    ("Minulla on noin viiden vuoden käytännön kokemus.", ()),
    ("Koko kehityksen elinkaaren parissa.", ()),
    ("Uusien toiminnallisuuksien toteutuksesta tuotantoon.", ()),
    ("Ymmärrän asiakkaan tarpeita.", ()),
    ("Juuri kyseiseen tilanteeseen sopiva ratkaisu.", ()),
    ("Työskentelen varsinaisen tehtävän ulkopuolella.", ()),
    ("Minulla on oma koti.", ()),
    ("Tarkistin asetukset eilen.", ()),
    ("Tämä on hyvä kirja.", ()),
]


def candidates(text, voikko):
    words = list(WORD_RE.finditer(text))
    for size in (2, 3):
        for i in range(len(words) - size + 1):
            group = words[i:i + size]
            if any(re.fullmatch(r"[ \t]+", text[a.end():b.start()]) is None
                   for a, b in zip(group, group[1:])):
                continue
            combined = "".join(m.group() for m in group)
            analyses = voikko.analyze(combined)
            if not any(a.get("STRUCTURE", "").count("=") >= size for a in analyses):
                continue
            original = text[group[0].start():group[-1].end()]
            first_analyses = voikko.analyze(group[0].group())
            first_genitive = bool(first_analyses) and all(
                a.get("SIJAMUOTO") == "omanto" for a in first_analyses
            )
            first_adjective = bool(first_analyses) and all(
                a.get("CLASS") in {"laatusana", "nimisana_laatusana"}
                for a in first_analyses
            )
            # Candidate filter under investigation, NOT yet a production rule.
            conservative = not (first_genitive or first_adjective)
            yield original, combined, size, conservative


def evaluate(voikko):
    totals = {"baseline": [0, 0, 0], "filtered": [0, 0, 0]}
    print("TESTI: nykyinen vs. alustava varovainen suodatus")
    print("HUOM: testitapaukset ovat rajallinen esimerkkijoukko.\n")
    for text, expected in CASES:
        found = list(candidates(text, voikko))
        print("LAUSE:", text)
        print("  Odotetut:", ", ".join(expected) if expected else "ei ehdotuksia")
        for name, selected in (
            ("baseline", found),
            ("filtered", [x for x in found if x[3]]),
        ):
            actual = {x[0].lower() for x in selected}
            wanted = {x.lower() for x in expected}
            tp = len(actual & wanted)
            fp = len(actual - wanted)
            fn = len(wanted - actual)
            for j, v in enumerate((tp, fp, fn)):
                totals[name][j] += v
            print(f"  {name}: {', '.join(x[0] + ' -> ' + x[1] for x in selected) or 'ei ehdotuksia'}")
            print(f"    oikein={tp}, turhia={fp}, puuttuu={fn}")
        print()
    print("=== YHTEENVETO ===")
    for name, (tp, fp, fn) in totals.items():
        precision = tp / (tp + fp) if tp + fp else 0
        recall = tp / (tp + fn) if tp + fn else 0
        print(f"{name}: oikein={tp}, turhia={fp}, puuttuu={fn}, "
              f"tarkkuus={precision:.1%}, kattavuus={recall:.1%}")
    print("Tulokset kuvaavat vain tätä käsin merkittyä testijoukkoa.")


def main():
    dll_path = os.environ.get("VOIKKO_DLL_PATH", "C:/Voikko")
    dictionary_path = os.environ.get("VOIKKO_DICTIONARY_PATH", "C:/Voikko/dict")
    if os.name == "nt":
        os.add_dll_directory(dll_path)
    Voikko.setLibrarySearchPath(dll_path)
    checker = Voikko("fi", dictionary_path)
    try:
        evaluate(checker)
    finally:
        checker.terminate()


if __name__ == "__main__":
    main()
