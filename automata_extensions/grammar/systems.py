
"""Résolution de systèmes d'équations rationnelles."""

from automata_extensions.fa.regex_conversion import (
    _union,
    _concat,
    _star,
)


def _validate_system(coefficients, constants):
    """Vérifie la cohérence d'un système d'équations rationnelles."""

    variables = list(constants)

    if set(coefficients) != set(constants):
        raise ValueError(
            "Les variables des coefficients et des constantes "
            "doivent être identiques."
        )

    for variable in variables:
        if set(coefficients[variable]) != set(variables):
            raise ValueError(
                f"Coefficients incomplets pour {variable}."
            )

    return variables


def _solve_for_target(coefficients, constants, variables, target):
    """Résout le système pour une seule variable cible."""

    A = {
        variable: dict(coefficients[variable])
        for variable in variables
    }
    B = dict(constants)

    eliminated_variables = [
        variable for variable in variables
        if variable != target
    ]

    for eliminated in eliminated_variables:
        loop = _star(A[eliminated][eliminated])

        remaining = [
            variable for variable in variables
            if variable != eliminated
        ]

        eliminated_constant = _concat(
            loop,
            B[eliminated],
        )

        eliminated_row = {
            variable: _concat(
                loop,
                A[eliminated][variable],
            )
            for variable in remaining
        }

        for variable in remaining:
            incoming = A[variable][eliminated]

            B[variable] = _union(
                B[variable],
                _concat(incoming, eliminated_constant),
            )

            for destination in remaining:
                A[variable][destination] = _union(
                    A[variable][destination],
                    _concat(
                        incoming,
                        eliminated_row[destination],
                    ),
                )

        for variable in remaining:
            A[variable].pop(eliminated, None)

        A.pop(eliminated)
        B.pop(eliminated)
        variables.remove(eliminated)

    return _concat(
        _star(A[target][target]),
        B[target],
    )


def solve_rational_system(coefficients, constants):
    """
    Résout toutes les variables d'un système rationnel.

    Chaque équation est de la forme :

        X_i = union(A_ij X_j) union B_i

    Les coefficients et constantes sont des expressions rationnelles.
    None représente le langage vide.
    """

    return solve_system(coefficients, constants)


def solve_system(coefficients, constants, target_variables=None):
    """
    Résout un système d'équations rationnelles.

    Chaque variable cible est résolue indépendamment en éliminant
    toutes les autres variables.

    target_variables permet de demander uniquement certaines
    solutions.
    """

    variables = _validate_system(coefficients, constants)

    if target_variables is None:
        targets = variables
    else:
        targets = list(target_variables)

    if not set(targets).issubset(variables):
        raise ValueError("Variable cible inconnue.")

    solutions = {}

    for target in targets:
        solutions[target] = _solve_for_target(
            coefficients,
            constants,
            list(variables),
            target,
        )

    return solutions
