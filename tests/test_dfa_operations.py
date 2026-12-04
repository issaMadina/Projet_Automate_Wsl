
import pytest

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def automate_a():
    return ExtendedDFA(
        states={"a0", "a1", "a2"},
        input_symbols={"a", "b"},
        transitions={
            "a0": {"a": "a1", "b": "a0"},
            "a1": {"a": "a1", "b": "a2"},
            "a2": {"a": "a2", "b": "a2"},
        },
        initial_state="a0",
        final_states={"a1", "a2"},
        allow_partial=False,
    )


@pytest.fixture
def automate_b():
    return ExtendedDFA(
        states={"b0", "b1"},
        input_symbols={"a", "b"},
        transitions={
            "b0": {"a": "b0", "b": "b1"},
            "b1": {"a": "b1", "b": "b1"},
        },
        initial_state="b0",
        final_states={"b1"},
        allow_partial=False,
    )


def test_union_accepts_words_from_a(automate_a, automate_b):
    resultat = automate_a.union(automate_b)
    assert resultat.accepts_word("a")
    assert resultat.accepts_word("ab")


def test_union_accepts_words_from_b(automate_a, automate_b):
    resultat = automate_a.union(automate_b)
    assert resultat.accepts_word("b")


def test_union_rejects_word_rejected_by_both(automate_a, automate_b):
    resultat = automate_a.union(automate_b)
    assert not resultat.accepts_word("")


def test_intersection_accepts_common_word(automate_a, automate_b):
    resultat = automate_a.intersection(automate_b)
    assert resultat.accepts_word("ab")


def test_intersection_rejects_word_only_in_a(automate_a, automate_b):
    resultat = automate_a.intersection(automate_b)
    assert not resultat.accepts_word("a")


def test_intersection_rejects_word_only_in_b(automate_a, automate_b):
    resultat = automate_a.intersection(automate_b)
    assert not resultat.accepts_word("b")


def test_difference_accepts_word_only_in_a(automate_a, automate_b):
    resultat = automate_a.difference(automate_b)
    assert resultat.accepts_word("a")


def test_difference_rejects_common_word(automate_a, automate_b):
    resultat = automate_a.difference(automate_b)
    assert not resultat.accepts_word("ab")


def test_difference_rejects_word_only_in_b(automate_a, automate_b):
    resultat = automate_a.difference(automate_b)
    assert not resultat.accepts_word("b")


def test_operations_return_extended_dfa(automate_a, automate_b):
    assert isinstance(automate_a.union(automate_b), ExtendedDFA)
    assert isinstance(automate_a.intersection(automate_b), ExtendedDFA)
    assert isinstance(automate_a.difference(automate_b), ExtendedDFA)


def test_different_alphabets():
    a = ExtendedDFA(
        states={"p0", "p1"},
        input_symbols={"a"},
        transitions={
            "p0": {"a": "p1"},
            "p1": {"a": "p1"},
        },
        initial_state="p0",
        final_states={"p1"},
        allow_partial=True,
    )

    b = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"b"},
        transitions={
            "q0": {"b": "q1"},
            "q1": {"b": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    union = a.union(b)
    intersection = a.intersection(b)
    difference = a.difference(b)

    assert union.accepts_word("a")
    assert union.accepts_word("b")

    assert not intersection.accepts_word("a")
    assert not intersection.accepts_word("b")

    assert difference.accepts_word("a")
    assert not difference.accepts_word("b")


def test_invalid_automaton(automate_a):
    with pytest.raises(TypeError):
        automate_a.union("ceci n'est pas un automate")
