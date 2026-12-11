
import pytest

from automata_extensions.grammar.systems import solve_system


def test_single_equation():
    """Résout X = aX ∪ b."""

    coefficients = {
        "X": {"X": "a"},
    }

    constants = {
        "X": "b",
    }

    result = solve_system(coefficients, constants)

    assert result == {"X": "(a)*b"}


def test_two_equations_without_dependencies():
    """Résout deux équations indépendantes."""

    coefficients = {
        "X": {"X": None, "Y": None},
        "Y": {"X": None, "Y": None},
    }

    constants = {
        "X": "a",
        "Y": "b",
    }

    result = solve_system(coefficients, constants)

    assert result == {
        "X": "a",
        "Y": "b",
    }


def test_target_variable():
    """Conserve uniquement la variable demandée."""

    coefficients = {
        "X": {"X": None, "Y": "a"},
        "Y": {"X": None, "Y": None},
    }

    constants = {
        "X": "b",
        "Y": "c",
    }

    result = solve_system(
        coefficients,
        constants,
        target_variables={"X"},
    )

    assert set(result) == {"X"}


def test_unknown_target():
    """Refuse une variable cible inconnue."""

    coefficients = {
        "X": {"X": None},
    }

    constants = {"X": "a"}

    with pytest.raises(ValueError):
        solve_system(
            coefficients,
            constants,
            target_variables={"Z"},
        )


def test_inconsistent_system():
    """Refuse un système incohérent."""

    coefficients = {
        "X": {"X": "a"},
    }

    constants = {
        "Y": "b",
    }

    with pytest.raises(ValueError):
        solve_system(coefficients, constants)



def test_coupled_equations():
    """Résout correctement deux équations couplées."""

    coefficients = {
        "X": {"X": None, "Y": "a"},
        "Y": {"X": "c", "Y": None},
    }

    constants = {
        "X": "b",
        "Y": "d",
    }

    result = solve_system(coefficients, constants)

    assert result == {
        "X": "(ac)*(b|ad)",
        "Y": "(ca)*(d|cb)",
    }
