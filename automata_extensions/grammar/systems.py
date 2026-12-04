
"""Résolution de systèmes d'équations rationnelles."""

from automata_extensions.fa.regex_conversion import (
    EPSILON,
    _union,
    _concat,
    _star,
)


def solve_rational_system(coefficients, constants):
    """
    Résout un système d'équations rationnelles.

    Chaque équation est de la forme :

        X_i = union(A_ij X_j) union B_i

    coefficients :
        dictionnaire {variable: {variable: expression}}

    constants :
        dictionnaire {variable: expression}

    Retourne un dictionnaire contenant les solutions.
    """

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

    # Copie du système pour ne pas modifier les entrées.
    A = {
        variable: dict(coefficients[variable])
        for variable in variables
    }

    B = dict(constants)

    # Élimination de chaque variable.
    for eliminated in variables:

        loop = _star(A[eliminated][eliminated])

        remaining = [
            variable
            for variable in variables
            if variable != eliminated
        ]

        # Résolution de l'équation éliminée.
        B_eliminated = _concat(
            loop,
            B[eliminated],
        )

        coefficients_eliminated = {
            variable: _concat(
                loop,
                A[eliminated][variable],
            )
            for variable in remaining
        }

        # Substitution dans les autres équations.
        for variable in remaining:

            incoming = A[variable][eliminated]

            B[variable] = _union(
                B[variable],
                _concat(incoming, B_eliminated),
            )

            for destination in remaining:

                A[variable][destination] = _union(
                    A[variable][destination],
                    _concat(
                        incoming,
                        coefficients_eliminated[destination],
                    ),
                )

        # Suppression de la variable éliminée.
        for variable in remaining:
            A[variable].pop(eliminated, None)

        A.pop(eliminated)
        B.pop(eliminated)

        variables.remove(eliminated)

    return {}


def solve_system(coefficients, constants, target_variables=None):
    """
    Résout un système en conservant les variables demandées.

    target_variables permet de demander uniquement certaines
    solutions.
    """

    variables = list(constants)

    if set(coefficients) != set(constants):
        raise ValueError("Système incohérent.")

    for variable in variables:
        if set(coefficients[variable]) != set(variables):
            raise ValueError(
                f"Coefficients incomplets pour {variable}."
            )

    A = {
        variable: dict(coefficients[variable])
        for variable in variables
    }
    B = dict(constants)

    targets = (
        set(target_variables)
        if target_variables is not None
        else set(variables)
    )

    if not targets.issubset(variables):
        raise ValueError("Variable cible inconnue.")

    eliminated_variables = [
        variable
        for variable in variables
        if variable not in targets
    ]

    for eliminated in eliminated_variables:

        loop = _star(A[eliminated][eliminated])
        remaining = [
            variable
            for variable in variables
            if variable != eliminated
        ]

        B_eliminated = _concat(loop, B[eliminated])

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
                _concat(incoming, B_eliminated),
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

    # Résolution des équations restantes.
    solutions = {}

    for variable in variables:
        solutions[variable] = _concat(
            _star(A[variable][variable]),
            B[variable],
        )

    return solutions
