
import pytest

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def even_a_automaton():
    """Automate reconnaissant les mots contenant un nombre pair de a."""
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )


@pytest.fixture
def all_a_automaton():
    """Automate reconnaissant le langage a*."""
    return ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q0"},
        },
        initial_state="q0",
        final_states={"q0"},
    )


def test_even_a_monoid_order(even_a_automaton):
    monoid = even_a_automaton.syntactic_monoid()

    assert monoid.order == 2
    assert monoid.state_count == 2


def test_identity(even_a_automaton):
    monoid = even_a_automaton.syntactic_monoid()

    assert monoid.identity in monoid.elements
    assert monoid.multiply(
        monoid.identity,
        monoid.identity,
    ) == monoid.identity


def test_generator_square_is_identity(even_a_automaton):
    monoid = even_a_automaton.syntactic_monoid()

    _, generator = monoid.generators[0]

    assert monoid.power(generator, 2) == monoid.identity


def test_monoid_is_commutative(even_a_automaton):
    monoid = even_a_automaton.syntactic_monoid()

    assert monoid.is_commutative


def test_star_language_has_one_element(all_a_automaton):
    monoid = all_a_automaton.syntactic_monoid()

    assert monoid.order == 1
    assert monoid.state_count == 1


def test_power_zero(even_a_automaton):
    monoid = even_a_automaton.syntactic_monoid()

    _, generator = monoid.generators[0]

    assert monoid.power(generator, 0) == monoid.identity


def test_negative_power_raises_error(even_a_automaton):
    monoid = even_a_automaton.syntactic_monoid()

    _, generator = monoid.generators[0]

    with pytest.raises(ValueError):
        monoid.power(generator, -1)


def test_unknown_transformation_raises_error(even_a_automaton):
    monoid = even_a_automaton.syntactic_monoid()

    with pytest.raises(ValueError):
        monoid.multiply((99, 99), monoid.identity)

