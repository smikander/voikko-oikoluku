"""Suggest possible compounds with Voikko; suggestions are not grammar verdicts."""
import re

WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)
SPACE_RE = re.compile(r"[ \t]+")

# A conservative filter: these categories are especially likely to be
# ordinary separate modifiers rather than the start of a compound.
MODIFIER_CLASSES = {"laatusana", "nimisana_laatusana", "seikkasana"}


def _analyses(checker, word):
    return checker.analyze(word) or []


def _all_have(analyses, key, value):
    return bool(analyses) and all(a.get(key) == value for a in analyses)


def _all_in_classes(analyses, classes):
    return bool(analyses) and all(a.get("CLASS") in classes for a in analyses)


def _is_compound(analyses, count):
    return any(a.get("STRUCTURE", "").count("=") >= count for a in analyses)


def _reject_group(group, analyses_by_word):
    first = analyses_by_word[0]
    # Existing v0.4.1 filters, retained for compatibility.
    if _all_have(first, "SIJAMUOTO", "omanto"):
        return True
    if _all_in_classes(first, MODIFIER_CLASSES):
        return True

    # Reject a candidate when any internal word is unambiguously a
    # modifier/adverb; this can still miss or reject some genuine compounds.
    if any(_all_in_classes(a, {"seikkasana"}) for a in analyses_by_word[:-1]):
        return True

    return False


def find_compounds(text, checker):
    words = list(WORD_RE.finditer(text))
    word_analyses = [_analyses(checker, match.group()) for match in words]
    results = []

    for count in (2, 3):
        for i in range(len(words) - count + 1):
            group = words[i:i + count]
            if any(
                not SPACE_RE.fullmatch(text[a.end():b.start()])
                for a, b in zip(group, group[1:])
            ):
                continue

            combined = "".join(m.group() for m in group)
            analyses = _analyses(checker, combined)
            if not _is_compound(analyses, count):
                continue
            if _reject_group(group, word_analyses[i:i + count]):
                continue

            results.append({
                "type": "compound",
                "word": text[group[0].start():group[-1].end()],
                "start": group[0].start(),
                "end": group[-1].end(),
                "suggestions": [combined],
                "parts": count,
            })

    return sorted(results, key=lambda x: (x["start"], -x["parts"], x["end"]))
