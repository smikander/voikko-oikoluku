
"""Test Voikko's morphological analysis for two- and three-word compounds.

Requires libvoikko and the local Windows Voikko installation.
Run: python test_three_part_compounds.py
"""

import re
from libvoikko import Voikko

DLL_DIR = "C:/Voikko"
DICTIONARY_DIR = "C:/Voikko/dict"
WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)

SENTENCES = [
    "Sähkö posti viestit saapuivat eilen.",
    "Luin sähkö posti viestit aamulla.",
    "Tarkistin käyttö liittymän asetukset.",
    "Kirjoitin ohjelmisto kehitys suunnitelman.",
    "Tieto kone ohjelma toimii hyvin.",
    "Tekstissä on kirjoitus virhe.",
    "Sähkö auto on latauksessa.",
    "Minulla on oma koti.",
    "Tarkistin käyttö liittymän.",
    "Tämä on hyvä kirja.",
]


def find_candidates(text, checker):
    words = list(WORD_RE.finditer(text))
    candidates = []
    for count in (2, 3):
        for i in range(len(words) - count + 1):
            group = words[i:i + count]
            if any(not text[a.end():b.start()].isspace() for a, b in zip(group, group[1:])):
                continue
            combined = "".join(m.group() for m in group)
            analyses = checker.analyze(combined)
            structures = sorted({
                a.get("STRUCTURE", "")
                for a in analyses
                if a.get("STRUCTURE", "").count("=") >= count
            })
            if structures:
                candidates.append({
                    "source": text[group[0].start():group[-1].end()],
                    "suggestion": combined,
                    "start": group[0].start(),
                    "end": group[-1].end(),
                    "parts": count,
                    "structures": structures,
                })
    return sorted(candidates, key=lambda c: (c["start"], -c["parts"]))


def main():
    Voikko.setLibrarySearchPath(DLL_DIR)
    checker = Voikko("fi", DICTIONARY_DIR)
    try:
        for sentence in SENTENCES:
            print(f"\nLAUSE: {sentence}")
            candidates = find_candidates(sentence, checker)
            if not candidates:
                print("Ei yhdyssanaehdotuksia.")
            for item in candidates:
                print(f"{item['parts']} osaa: {item['source']} -> {item['suggestion']}")
                print(f"  Merkit: {item['start']}-{item['end']}")
                print(f"  Rakenne: {', '.join(item['structures'])}")
    finally:
        checker.terminate()


if __name__ == "__main__":
    main()
