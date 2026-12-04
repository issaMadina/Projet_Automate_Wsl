
import pytest

from automata_extensions.grammar.arden import (
    solve_arden,
    solve_arden_equation,
)


def test_basic_arden_solution():
    """Résout X = aX ∪ b."""

    result = solve_arden("a", "b")

    assert result == "(a)*b"


def test_arden_with_union():
    """Résout X = (a ∪ b)X ∪ c."""

    result = solve_arden("(a|b)", "c")

    assert result == "((a|b))*c"


def test_empty_coefficient():
    """Résout X = ∅X ∪ b."""

    assert solve_arden(None, "b") == "b"


def test_empty_constant():
    """Résout X = aX ∪ ∅."""

    assert solve_arden("a", None) is None


def test_both_empty():
    """Résout X = ∅X ∪ ∅."""

    assert solve_arden(None, None) is None


def test_epsilon_coefficient_rejected():
    """Refuse un coefficient égal à epsilon."""

    with pytest.raises(ValueError):
        solve_arden("()", "b")


def test_equation_dictionary():
    """Vérifie la résolution avec un dictionnaire."""

    equation = {
        "coefficient": "a",
        "constant": "b",
    }

    assert solve_arden_equation(equation) == "(a)*b"


def test_invalid_equation_type():
    """Refuse une équation qui n'est pas un dictionnaire."""

    with pytest.raises(TypeError):
        solve_arden_equation("X = aX + b")


def test_missing_equation_field():
    """Refuse une équation incomplète."""

    with pytest.raises(ValueError):
        solve_arden_equation({"coefficient": "a"})
