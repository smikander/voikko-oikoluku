from fake_voikko import FakeVoikko
from compound_detector import find_compounds


def suggestions(text):
    return find_compounds(text, FakeVoikko())


def test_two_part_compound():
    text = "Tekstissä on kirjoitus virhe."
    issues = suggestions(text)
    assert any(i["word"] == "kirjoitus virhe" and i["suggestions"] == ["kirjoitusvirhe"] for i in issues)


def test_three_part_compound_and_overlaps():
    issues = suggestions("sähkö posti viestit")
    assert {i["suggestions"][0] for i in issues} == {"sähköposti", "postiviestit", "sähköpostiviestit"}
    assert {i["parts"] for i in issues} == {2, 3}


def test_offsets():
    text = "Luin sähkö posti viestit aamulla."
    for issue in suggestions(text):
        assert text[issue["start"]:issue["end"]] == issue["word"]


def test_no_join_across_punctuation_or_newlines():
    for text in ["kirjoitus, virhe", "kirjoitus\nvirhe", "kirjoitus. virhe", "kirjoitus  \n virhe"]:
        assert not suggestions(text)


def test_tabs_and_spaces_are_supported():
    assert any(i["suggestions"] == ["kirjoitusvirhe"] for i in suggestions("kirjoitus\t virhe"))


def test_inflection_is_not_compound():
    assert suggestions("auto on") == []


def test_adjective_modifier_filtered():
    assert suggestions("oma koti") == []


def test_empty_and_single_word():
    assert suggestions("") == []
    assert suggestions("kirjoitusvirhe") == []


def test_sorted_by_position():
    issues = suggestions("kirjoitus virhe ja sähkö posti viestit")
    assert [i["start"] for i in issues] == sorted(i["start"] for i in issues)
