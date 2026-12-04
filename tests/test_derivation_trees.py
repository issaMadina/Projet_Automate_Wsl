import pytest
from automata_extensions.grammar import (
    RegularGrammar,
    DerivationNode,
)


@pytest.fixture
def grammar():
    """Grammaire S -> aA, A -> b | aA | epsilon."""

    return RegularGrammar(
        nonterminals=frozenset({"S", "A"}),
        terminals=frozenset({"a", "b"}),
        productions={
            "S": {("a", "A")},
            "A": {
                ("b",),
                ("a", "A"),
                (),
            },
        },
        start_symbol="S",
    )


def test_derivation_tree_exists(grammar):
    """Vérifie la construction d'un arbre."""

    tree = grammar.derivation_tree("ab")

    assert tree is not None
    assert isinstance(tree, DerivationNode)
    assert tree.symbol == "S"


def test_derivation_tree_structure(grammar):
    """Vérifie la structure de l'arbre pour le mot ab."""

    tree = grammar.derivation_tree("ab")

    assert tree.production == ("a", "A")
    assert tree.children[0].symbol == "a"

    node_a = tree.children[1]

    assert node_a.symbol == "A"
    assert node_a.production == ("b",)
    assert node_a.children[0].symbol == "b"


def test_multiple_word_lengths(grammar):
    """Vérifie plusieurs mots acceptés."""

    for word in ["ab", "aab", "aaab"]:
        assert grammar.derivation_tree(word) is not None

def test_invalid_word_has_no_tree(grammar):
    """Vérifie les mots acceptés et rejetés."""

    assert grammar.derivation_tree("") is None
    assert grammar.derivation_tree("b") is None
    assert grammar.derivation_tree("ba") is None

    assert grammar.derivation_tree("a") is not None

def test_all_derivation_trees(grammar):
    """Vérifie que la méthode retourne un tuple d'arbres."""

    trees = grammar.derivation_trees("aaab")

    assert isinstance(trees, tuple)
    assert len(trees) >= 1

    for tree in trees:
        assert isinstance(tree, DerivationNode)


def test_epsilon_derivation():
    """Vérifie la dérivation du mot vide."""

    grammar = RegularGrammar(
        nonterminals=frozenset({"S"}),
        terminals=frozenset({"a"}),
        productions={"S": {()}},
        start_symbol="S",
    )

    tree = grammar.derivation_tree("")

    assert tree is not None
    assert tree.symbol == "S"
    assert tree.children[0].symbol == "ε"


def test_non_string_word(grammar):
    """Vérifie le rejet d'une entrée qui n'est pas une chaîne."""

    import pytest

    with pytest.raises(TypeError):
        grammar.derivation_tree(123)
