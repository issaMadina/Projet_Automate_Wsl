
import pytest

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def automate_a():
    """Reconnaît le langage a+ : a, aa, aaa, ..."""
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )


@pytest.fixture
def automate_b():
    """Reconnaît le langage b+ : b, bb, bbb, ..."""
    return ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"b"},
        transitions={
            "p0": {"b": "p1"},
            "p1": {"b": "p1"},
        },
        initial_state="p0",
        final_states={"p1"},
        allow_partial=True,
    )


def test_concatenation_accepte(automate_a, automate_b):
    resultat = automate_a.concatenate(automate_b)

    assert resultat.accepts_input("ab")
    assert resultat.accepts_input("aab")
    assert resultat.accepts_input("abb")
    assert resultat.accepts_input("aabb")


def test_concatenation_refuse(automate_a, automate_b):
    resultat = automate_a.concatenate(automate_b)

    assert not resultat.accepts_input("")
    assert not resultat.accepts_input("a")
    assert not resultat.accepts_input("b")
    assert not resultat.accepts_input("aba")


def test_kleene_star_accepte(automate_a):
    resultat = automate_a.kleene_star()

    assert resultat.accepts_input("")
    assert resultat.accepts_input("a")
    assert resultat.accepts_input("aa")
    assert resultat.accepts_input("aaaa")


def test_kleene_star_refuse(automate_a):
    resultat = automate_a.kleene_star()

    assert not resultat.accepts_input("b")
    assert not resultat.accepts_input("ab")


def test_kleene_star_langage_vide():
    automate = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
        allow_partial=True,
    )

    resultat = automate.kleene_star()

    assert resultat.accepts_input("")
    assert not resultat.accepts_input("a")

