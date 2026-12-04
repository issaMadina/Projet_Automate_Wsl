
import pytest

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def automate():
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1", "b": "q2"},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


def test_derivative_accepte(automate):
    resultat = automate.brzozowski_derivative("a")

    assert resultat.accepts_input("b")
    assert resultat.accepts_input("ab")


def test_derivative_refuse(automate):
    resultat = automate.brzozowski_derivative("a")

    assert not resultat.accepts_input("")
    assert not resultat.accepts_input("a")


def test_derivative_mot_vide(automate):
    resultat = automate.brzozowski_derivative("")

    assert resultat.accepts_input("ab")
    assert not resultat.accepts_input("a")


def test_derivative_mot_inconnu(automate):
    resultat = automate.brzozowski_derivative("x")

    assert not resultat.accepts_input("")


def test_brzozowski_automaton_accepte(automate):
    resultat = automate.brzozowski_automaton()

    assert resultat.accepts_input("ab")
    assert resultat.accepts_input("aab")
    assert resultat.accepts_input("aaab")


def test_brzozowski_automaton_refuse(automate):
    resultat = automate.brzozowski_automaton()

    assert not resultat.accepts_input("")
    assert not resultat.accepts_input("a")
    assert not resultat.accepts_input("b")
    assert not resultat.accepts_input("aba")
