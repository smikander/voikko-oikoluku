from libvoikko import Voikko

Voikko.setLibrarySearchPath("C:/Voikko")

sentences = [
    "Tarkistin käyttö liittymän asetukset.",
    "Minulla on oma koti.",
    "Sähkö posti viestit saapuivat eilen.",
    "Kirjoitin ohjelmisto kehitys suunnitelman.",
    "Tieto kone ohjelma toimii hyvin.",
    "Sähkö auto on latauksessa.",
]

comparisons = [
    "tarkistin", "tarkistinkäyttö", "käyttö", "liittymän",
    "käyttöliittymän", "oma", "koti", "omakoti",
    "sähkö", "posti", "viestit", "sähköpostiviestit",
    "kirjoitin", "ohjelmisto", "kehitys", "suunnitelman",
    "ohjelmistokehityssuunnitelman", "auto", "on", "autoon",
]


def show_analysis(voikko, word):
    analyses = voikko.analyze(word)
    print(f"  {word}: {len(analyses)} analyysi(a)")
    if not analyses:
        print("    Ei analyysia")
    for index, analysis in enumerate(analyses, start=1):
        fields = ["CLASS", "BASEFORM", "SIJAMUOTO", "NUMBER", "MOOD", "TENSE", "PERSON", "PARTICIPLE", "STRUCTURE"]
        details = ", ".join(f"{field}={analysis[field]}" for field in fields if field in analysis)
        print(f"    {index}. {details}")


voikko = Voikko("fi", "C:/Voikko/dict")
try:
    print("=== LAUSEIDEN SANOJEN ANALYYSIT ===")
    for sentence in sentences:
        print(f"\nLAUSE: {sentence}")
        for word in sentence.rstrip(".!?").split():
            show_analysis(voikko, word.strip(",;:!?()[]\""))

    print("\n=== VERTAILUSANAT JA YHDISTELMAT ===")
    for word in comparisons:
        show_analysis(voikko, word)
finally:
    voikko.terminate()
