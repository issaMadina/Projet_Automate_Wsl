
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


def test_left_quotient_accepte(automate):
    resultat = automate.left_quotient("a")

    assert resultat.accepts_input("b")
    assert resultat.accepts_input("ab")
    assert resultat.accepts_input("aab")


def test_left_quotient_refuse(automate):
    resultat = automate.left_quotient("a")

    assert not resultat.accepts_input("")
    assert not resultat.accepts_input("a")


def test_left_quotient_mot_inconnu(automate):
    resultat = automate.left_quotient("x")

    assert not resultat.accepts_input("")


def test_right_quotient_accepte(automate):
    resultat = automate.right_quotient("b")

    assert resultat.accepts_input("a")
    assert resultat.accepts_input("aa")
    assert resultat.accepts_input("aaa")


def test_right_quotient_refuse(automate):
    resultat = automate.right_quotient("b")

    assert not resultat.accepts_input("")
    assert not resultat.accepts_input("b")
    assert not resultat.accepts_input("ab")


def test_right_quotient_mot_vide(automate):
    resultat = automate.right_quotient("")

    assert resultat.accepts_input("ab")
    assert not resultat.accepts_input("a")
