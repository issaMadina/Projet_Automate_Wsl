
import pytest

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def automate():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q3"},
            "q2": {"a": "q3"},
            "q3": {"b": "q3"},
            "q4": {},
        },
        initial_state="q0",
        final_states={"q3"},
        allow_partial=True,
    )


# ==================================================
# TEST 24 : HAS SELF LOOP
# ==================================================

def test_has_self_loop(automate):
    assert automate.has_self_loop("q3") is True
    assert automate.has_self_loop("q0") is False
    assert automate.has_self_loop("q4") is False


def test_has_self_loop_unknown_state(automate):
    with pytest.raises(ValueError):
        automate.has_self_loop("q5")


# ==================================================
# TEST 25 : SELF LOOP SYMBOLS
# ==================================================

def test_self_loop_symbols(automate):
    assert automate.self_loop_symbols("q3") == {"b"}
    assert automate.self_loop_symbols("q0") == set()
    assert automate.self_loop_symbols("q4") == set()


def test_self_loop_symbols_unknown_state(automate):
    with pytest.raises(ValueError):
        automate.self_loop_symbols("q5")


# ==================================================
# TEST 26 : TRANSITION COUNT
# ==================================================

def test_transition_count(automate):
    assert automate.transition_count() == 5


# ==================================================
# TEST 27 : IS COMPLETE
# ==================================================

def test_is_complete_false(automate):
    assert automate.is_complete() is False


def test_is_complete_true():
    complet = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q0", "b": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=False,
    )

    assert complet.is_complete() is True


# ==================================================
# TEST 28 : MISSING TRANSITIONS
# ==================================================

def test_missing_transitions(automate):
    resultat = automate.missing_transitions()

    assert resultat["q0"] == set()
    assert resultat["q1"] == {"b"}
    assert resultat["q2"] == {"b"}
    assert resultat["q3"] == {"a"}
    assert resultat["q4"] == {"a", "b"}


def test_missing_transitions_unknown_alphabet():
    complet = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
        allow_partial=False,
    )

    assert complet.missing_transitions() == {"q0": frozenset()}

