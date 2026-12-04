
"""Résolution d'équations rationnelles avec le lemme d'Arden."""

from automata_extensions.fa.regex_conversion import (
    EPSILON,
    _union,
    _concat,
    _star,
)


def solve_arden(coefficient, constant):
    """
    Résout X = A X ∪ B grâce au lemme d'Arden.

    coefficient représente A.
    constant représente B.

    Les expressions sont des chaînes de caractères.
    None représente le langage vide.
    '()' représente epsilon.

    La solution est A*B si epsilon n'appartient pas à A.
    """

    if coefficient == EPSILON:
        raise ValueError(
            "Le coefficient contient epsilon : "
            "la condition du lemme d'Arden n'est pas satisfaite."
        )

    if coefficient is None:
        return constant

    if constant is None:
        return None

    return _concat(_star(coefficient), constant)


def solve_arden_equation(equation):
    """
    Résout une équation de la forme X = A X ∪ B.

    equation est un dictionnaire contenant :
        'coefficient': expression A
        'constant': expression B
    """

    if not isinstance(equation, dict):
        raise TypeError("L'équation doit être un dictionnaire.")

    if "coefficient" not in equation or "constant" not in equation:
        raise ValueError(
            "L'équation doit contenir coefficient et constant."
        )

    return solve_arden(
        equation["coefficient"],
        equation["constant"],
    )
