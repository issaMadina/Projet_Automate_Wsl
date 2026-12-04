
import pytest

from automata_extensions.fa import ExtendedDFA


@pytest.fixture
def source():
    """Automate source avec deux états."""

    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )


@pytest.fixture
def target():
    """Automate cible."""

    return ExtendedDFA(
        states={"A", "B"},
        input_symbols={"a"},
        transitions={
            "A": {"a": "B"},
            "B": {"a": "B"},
        },
        initial_state="A",
        final_states={"B"},
    )


def test_valid_morphism(source, target):
    """Vérifie un morphisme correct."""

    mapping = {"q0": "A", "q1": "B"}

    assert source.is_morphism_to(target, mapping)


def test_invalid_morphism(source, target):
    """Vérifie le rejet d'une application incorrecte."""

    mapping = {"q0": "B", "q1": "A"}

    assert not source.is_morphism_to(target, mapping)


def test_morphism_image(source):
    """Vérifie le calcul de l'image."""

    mapping = {"q0": "A", "q1": "B"}

    assert source.morphism_image(mapping) == frozenset({"A", "B"})


def test_missing_mapping(source):
    """Vérifie le rejet d'une application incomplète."""

    with pytest.raises(ValueError):
        source.morphism_image({"q0": "A"})


def test_quotient_by_morphism(source):
    """Vérifie la construction d'un quotient."""

    mapping = {"q0": "A", "q1": "B"}

    quotient = source.quotient_by_morphism(mapping)

    assert quotient.states == {"A", "B"}
    assert quotient.initial_state == "A"
    assert quotient.final_states == {"B"}

    assert quotient.accepts_input("a")
    assert quotient.accepts_input("aa")
    assert not quotient.accepts_input("")


def test_incompatible_fusion(source):
    """Vérifie le rejet d'une fusion incompatible."""

    mapping = {
        "q0": "A",
        "q1": "A",
    }

    with pytest.raises(ValueError):
        source.quotient_by_morphism(mapping)
