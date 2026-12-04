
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


@pytest.fixture
def equivalent_dfa():
    """Automate contenant deux états équivalents."""

    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
            "q2": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1", "q2"},
    )


def test_myhill_nerode_classes(simple_dfa):
    """Vérifie les classes d'un automate minimal."""

    classes = simple_dfa.myhill_nerode_classes()

    assert len(classes) == 2
    assert frozenset({"q0"}) in classes
    assert frozenset({"q1"}) in classes


def test_equivalent_states(equivalent_dfa):
    """Vérifie le regroupement des états équivalents."""

    classes = equivalent_dfa.myhill_nerode_classes()

    assert frozenset({"q1", "q2"}) in classes
    assert frozenset({"q0"}) in classes


def test_class_of_state(equivalent_dfa):
    """Vérifie la recherche d'une classe."""

    result = equivalent_dfa.myhill_nerode_class_of("q1")

    assert result == frozenset({"q1", "q2"})


def test_unknown_state(equivalent_dfa):
    """Vérifie le rejet d'un état inconnu."""

    with pytest.raises(ValueError):
        equivalent_dfa.myhill_nerode_class_of("inconnu")


def test_minimal_automaton(simple_dfa):
    """Vérifie la minimalité."""

    assert simple_dfa.is_minimal()


def test_non_minimal_automaton(equivalent_dfa):
    """Vérifie qu'un automate avec des états équivalents n'est pas minimal."""

    assert not equivalent_dfa.is_minimal()


def test_incomplete_automaton():
    """Vérifie le traitement des transitions manquantes."""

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

    classes = automate.myhill_nerode_classes()

    assert frozenset({"q0"}) in classes
    assert frozenset({"q1"}) in classes

