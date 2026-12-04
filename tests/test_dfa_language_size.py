
import pytest

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def automate_fini():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q3"},
            "q2": {"b": "q3"},
            "q3": {},
        },
        initial_state="q0",
        final_states={"q1", "q3"},
        allow_partial=True,
    )


@pytest.fixture
def automate_infini():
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


@pytest.fixture
def automate_vide():
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states=set(),
        allow_partial=True,
    )


# ==================================================
# TEST 39 : LANGUAGE SIZE
# ==================================================

def test_language_size_finite(automate_fini):
    assert automate_fini.language_size() == 3


def test_language_size_infinite(automate_infini):
    assert automate_infini.language_size() == float("inf")


def test_language_size_empty(automate_vide):
    assert automate_vide.language_size() == 0


# ==================================================
# TEST 40 : IS LANGUAGE FINITE
# ==================================================

def test_is_language_finite_true(automate_fini):
    assert automate_fini.is_language_finite() is True


def test_is_language_finite_false(automate_infini):
    assert automate_infini.is_language_finite() is False


# ==================================================
# TEST 41 : COUNT ACCEPTED WORDS
# ==================================================

def test_count_accepted_words_length_zero(automate_fini):
    assert automate_fini.count_accepted_words(0) == 0


def test_count_accepted_words_length_one(automate_fini):
    assert automate_fini.count_accepted_words(1) == 1


def test_count_accepted_words_length_two(automate_fini):
    assert automate_fini.count_accepted_words(2) == 3


def test_count_accepted_words_length_three(automate_fini):
    assert automate_fini.count_accepted_words(3) == 3


def test_count_accepted_words_negative_length(automate_fini):
    with pytest.raises(ValueError):
        automate_fini.count_accepted_words(-1)


def test_count_accepted_words_invalid_type(automate_fini):
    with pytest.raises(TypeError):
        automate_fini.count_accepted_words("2")
