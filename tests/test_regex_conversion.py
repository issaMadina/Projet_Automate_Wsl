
import pytest

from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA


@pytest.fixture
def automate():
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "a": "q0",
                "b": "q1",
            },
            "q1": {
                "b": "q1",
            },
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )


def verifier_expression(expression, automate):
    assert expression is not None
    assert isinstance(expression, str)

    converti = ExtendedNFA.from_regex(
        expression,
        input_symbols={"a", "b"},
    )

    mots = [
        "",
        "a",
        "b",
        "ab",
        "aab",
        "abb",
        "aaab",
        "aabb",
        "bbb",
        "ba",
        "aba",
        "bbab",
    ]

    for mot in mots:
        assert converti.accepts_input(mot) == automate.accepts_input(mot), (
            f"Erreur pour le mot {mot!r}, regex obtenue : {expression}"
        )


def test_elimination_etats(automate):
    expression = automate.to_regex_state_elimination()
    verifier_expression(expression, automate)


def test_lemme_arden(automate):
    expression = automate.to_regex_arden()
    verifier_expression(expression, automate)


def test_les_deux_methodes_equivalentes(automate):
    regex1 = automate.to_regex_state_elimination()
    regex2 = automate.to_regex_arden()

    afn1 = ExtendedNFA.from_regex(
        regex1,
        input_symbols={"a", "b"},
    )

    afn2 = ExtendedNFA.from_regex(
        regex2,
        input_symbols={"a", "b"},
    )

    mots = ["", "a", "b", "ab", "aab", "abb", "bbb", "aba"]

    for mot in mots:
        assert afn1.accepts_input(mot) == afn2.accepts_input(mot)
