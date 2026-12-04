
import pytest

from automata_extensions.fa import ExtendedDFA
from automata_extensions.grammar import RegularGrammar


@pytest.fixture
def automate():
    """Automate reconnaissant le langage a*b."""

    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "a": "q0",
                "b": "q1",
            },
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )


def test_automaton_to_regular_grammar(automate):
    """Vérifie la conversion automate vers grammaire."""

    grammar = automate.to_regular_grammar()

    assert grammar.start_symbol in grammar.nonterminals
    assert grammar.terminals == frozenset({"a", "b"})
    assert len(grammar.nonterminals) == 2

    assert any(
        len(rule) == 0
        for rules in grammar.productions.values()
        for rule in rules
    )


def test_grammar_to_nfa(automate):
    """Vérifie la conversion grammaire vers AFN."""

    grammar = automate.to_regular_grammar()
    nfa = grammar.to_nfa()

    assert nfa.accepts_input("b")
    assert nfa.accepts_input("ab")
    assert nfa.accepts_input("aab")

    assert not nfa.accepts_input("")
    assert not nfa.accepts_input("a")
    assert not nfa.accepts_input("ba")


def test_grammar_to_dfa(automate):
    """Vérifie la conversion grammaire vers AFD."""

    grammar = automate.to_regular_grammar()
    converted = ExtendedDFA.from_regular_grammar(grammar)

    assert converted.accepts_input("b")
    assert converted.accepts_input("ab")
    assert converted.accepts_input("aab")

    assert not converted.accepts_input("")
    assert not converted.accepts_input("a")
    assert not converted.accepts_input("ba")


def test_round_trip_conversion(automate):
    """Vérifie automate vers grammaire puis vers automate."""

    grammar = automate.to_regular_grammar()
    converted = ExtendedDFA.from_regular_grammar(grammar)

    words = [
        "",
        "a",
        "b",
        "ab",
        "aab",
        "aaab",
        "ba",
        "bb",
    ]

    for word in words:
        assert automate.accepts_input(word) == converted.accepts_input(word)


def test_grammar_is_immutable(automate):
    """Vérifie que la grammaire ne peut pas être modifiée."""

    grammar = automate.to_regular_grammar()

    with pytest.raises(TypeError):
        grammar.productions["inconnu"] = frozenset()

    with pytest.raises(AttributeError):
        grammar.nonterminals.add("Nouveau")


def test_invalid_start_symbol():
    """Vérifie le rejet d'un symbole initial invalide."""

    with pytest.raises(ValueError):
        RegularGrammar(
            nonterminals=frozenset({"A"}),
            terminals=frozenset({"a"}),
            productions={"A": {("a",)}},
            start_symbol="B",
        )


def test_invalid_production():
    """Vérifie le rejet d'une production non régulière."""

    with pytest.raises(ValueError):
        RegularGrammar(
            nonterminals=frozenset({"A", "B"}),
            terminals=frozenset({"a"}),
            productions={"A": {("a", "B", "A")}},
            start_symbol="A",
        )
