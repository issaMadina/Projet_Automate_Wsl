
import pytest

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def automate():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q1", "b": "q2"},
            "q2": {"a": "q3", "b": "q0"},
            "q3": {"a": "q3", "b": "q3"},
        },
        initial_state="q0",
        final_states={"q2", "q3"},
        allow_partial=False,
    )


# ==================================================
# TEST 29 : HAS TRANSITION
# ==================================================

def test_has_transition(automate):
    assert automate.has_transition("q0", "a") is True
    assert automate.has_transition("q0", "b") is True


def test_has_transition_unknown_values(automate):
    with pytest.raises(ValueError):
        automate.has_transition("q5", "a")

    with pytest.raises(ValueError):
        automate.has_transition("q0", "c")


# ==================================================
# TEST 30 : TRANSITION DESTINATION
# ==================================================

def test_transition_destination(automate):
    assert automate.transition_destination("q0", "a") == "q1"
    assert automate.transition_destination("q1", "b") == "q2"
    assert automate.transition_destination("q2", "a") == "q3"


# ==================================================
# TEST 31 : RUN WORD
# ==================================================

def test_run_word(automate):
    assert automate.run_word("ab") == "q2"
    assert automate.run_word("aba") == "q3"
    assert automate.run_word("") == "q0"


# ==================================================
# TEST 32 : ACCEPTS WORD
# ==================================================

def test_accepts_word(automate):
    assert automate.accepts_word("ab") is True
    assert automate.accepts_word("aba") is True
    assert automate.accepts_word("") is False
    assert automate.accepts_word("a") is False


def test_accepts_word_unknown_symbol(automate):
    with pytest.raises(ValueError):
        automate.accepts_word("ac")


# ==================================================
# TEST 33 : RUN WORD TRACE
# ==================================================

def test_run_word_trace(automate):
    assert automate.run_word_trace("ab") == (
        "q0", "q1", "q2"
    )

    assert automate.run_word_trace("aba") == (
        "q0", "q1", "q2", "q3"
    )


def test_run_word_trace_empty_word(automate):
    assert automate.run_word_trace("") == ("q0",)


def test_run_word_trace_unknown_symbol(automate):
    with pytest.raises(ValueError):
        automate.run_word_trace("ac")
