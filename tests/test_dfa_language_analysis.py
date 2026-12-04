
import pytest

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def automate():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q1", "b": "q2"},
            "q2": {"a": "q3", "b": "q0"},
            "q3": {"a": "q3", "b": "q3"},
            "q4": {"a": "q4", "b": "q4"},
        },
        initial_state="q0",
        final_states={"q2", "q3"},
        allow_partial=False,
    )


# ==================================================
# TEST 34 : REACHABLE FINAL STATES
# ==================================================

def test_reachable_final_states(automate):
    assert automate.reachable_final_states() == {
        "q2", "q3"
    }


def test_reachable_final_states_without_final():
    auto = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states=set(),
        allow_partial=False,
    )

    assert auto.reachable_final_states() == set()


# ==================================================
# TEST 35 : REACHABLE NON FINAL STATES
# ==================================================

def test_reachable_non_final_states(automate):
    assert automate.reachable_non_final_states() == {
        "q0", "q1"
    }


# ==================================================
# TEST 36 : ACCEPTED WORD FROM STATE
# ==================================================

def test_accepted_word_from_state(automate):
    assert automate.accepted_word_from_state("q0") == "ab"
    assert automate.accepted_word_from_state("q1") == "b"


def test_accepted_word_from_final_state(automate):
    assert automate.accepted_word_from_state("q2") == ""
    assert automate.accepted_word_from_state("q3") == ""


def test_accepted_word_from_unproductive_state(automate):
    assert automate.accepted_word_from_state("q4") is None


def test_accepted_word_from_unknown_state(automate):
    with pytest.raises(ValueError):
        automate.accepted_word_from_state("q5")


# ==================================================
# TEST 37 : SHORTEST ACCEPTED WORD
# ==================================================

def test_shortest_accepted_word(automate):
    assert automate.shortest_accepted_word() == "ab"


def test_shortest_accepted_word_initial_final():
    auto = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q0"},
        allow_partial=False,
    )

    assert auto.shortest_accepted_word() == ""


# ==================================================
# TEST 38 : LANGUAGE EMPTY
# ==================================================

def test_language_empty_false(automate):
    assert automate.language_empty() is False


def test_language_empty_true():
    auto = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states=set(),
        allow_partial=False,
    )

    assert auto.language_empty() is True


def test_language_empty_with_inaccessible_final():
    auto = ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=False,
    )

    assert auto.language_empty() is True
