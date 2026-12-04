
import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def simple_dfa():
    """Automate reconnaissant les mots qui se terminent par a."""

    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q1", "b": "q0"},
        },
        initial_state="q0",
        final_states={"q1"},
    )


def test_residual_automaton_states(simple_dfa):
    """Vérifie le nombre de quotients."""

    residual = simple_dfa.residual_automaton()

    assert len(residual.states) == 2


def test_residual_automaton_language(simple_dfa):
    """Vérifie que le langage est conservé."""

    residual = simple_dfa.residual_automaton()

    words = [
        "",
        "a",
        "b",
        "aa",
        "ab",
        "ba",
        "bb",
        "aba",
        "bba",
    ]

    for word in words:
        assert simple_dfa.accepts_input(word) == (
            residual.accepts_input(word)
        )


def test_residual_automaton_is_complete(simple_dfa):
    """Vérifie que toutes les transitions existent."""

    residual = simple_dfa.residual_automaton()

    for state in residual.states:
        for symbol in residual.input_symbols:
            assert symbol in residual.transitions[state]


def test_left_quotient_states(simple_dfa):
    """Vérifie le quotient à gauche."""

    assert simple_dfa.left_quotient_states("") == frozenset({"q0"})
    assert simple_dfa.left_quotient_states("a") == frozenset({"q1"})
    assert simple_dfa.left_quotient_states("b") == frozenset({"q0"})


def test_unknown_symbol(simple_dfa):
    """Vérifie le rejet d'un symbole inconnu."""

    with pytest.raises(ValueError):
        simple_dfa.left_quotient_states("x")


def test_residual_count(simple_dfa):
    """Vérifie le nombre de quotients."""

    assert simple_dfa.residual_count() == 2


def test_incomplete_automaton():
    """Vérifie la construction à partir d'un automate incomplet."""

    automate = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    residual = automate.residual_automaton()

    assert len(residual.states) == 3

    for state in residual.states:
        for symbol in residual.input_symbols:
            assert symbol in residual.transitions[state]
