
"""Conversion d'un automate déterministe en expression régulière."""

from automata_extensions.fa.nfa import ExtendedNFA


# None représente le langage vide.
EPSILON = "()"


def _union(a, b):
    """Union de deux expressions régulières."""
    if a is None:
        return b
    if b is None:
        return a
    if a == b:
        return a
    return f"({a}|{b})"


def _concat(*expressions):
    """Concaténation de plusieurs expressions."""
    result = []

    for expression in expressions:
        if expression is None:
            return None
        if expression == EPSILON:
            continue
        result.append(expression)

    return "".join(result) if result else EPSILON


def _star(expression):
    """Étoile de Kleene d'une expression."""
    if expression is None or expression == EPSILON:
        return EPSILON
    return f"({expression})*"


def _symbol_regex(symbol):
    """Vérifie qu'un symbole peut être utilisé dans une regex."""
    if len(symbol) != 1 or symbol in r"\|*+?&^().":
        raise ValueError(
            f"Le symbole {symbol!r} nécessite un échappement "
            "non pris en charge."
        )
    return symbol


class RegexConversionMixin:
    """Conversion d'un AFD en expression régulière."""

    def to_regex_state_elimination(self):
        """
        Méthode 53 : conversion par élimination des états.

        Retourne une expression régulière, ou None
        si le langage reconnu est vide.
        """

        states = list(self.states)

        # Création d'un nouvel état initial et d'un nouvel état final.
        new_start = object()
        new_final = object()

        nodes = [new_start] + states + [new_final]

        transitions = {
            state: {} for state in nodes
        }

        def add_edge(source, destination, expression):
            previous = transitions[source].get(destination)
            transitions[source][destination] = _union(
                previous, expression
            )

        # Ancien état initial.
        add_edge(new_start, self.initial_state, EPSILON)

        # Transitions originales.
        for state in self.states:
            for symbol, destination in (
                self.transitions.get(state, {}).items()
            ):
                add_edge(
                    state,
                    destination,
                    _symbol_regex(symbol),
                )

        # Anciens états finaux.
        for state in self.final_states:
            add_edge(state, new_final, EPSILON)

        # Élimination progressive des états originaux.
        for state in states:
            remaining = [node for node in nodes if node != state]

            loop = _star(
                transitions[state].get(state)
            )

            for source in remaining:
                incoming = transitions[source].get(state)

                if incoming is None:
                    continue

                for destination in remaining:
                    outgoing = transitions[state].get(destination)

                    if outgoing is None:
                        continue

                    new_expression = _concat(
                        incoming,
                        loop,
                        outgoing,
                    )

                    previous = transitions[source].get(destination)

                    transitions[source][destination] = _union(
                        previous,
                        new_expression,
                    )

            # Suppression de l'état éliminé.
            for node in nodes:
                transitions[node].pop(state, None)

            transitions.pop(state, None)
            nodes.remove(state)

        return transitions[new_start].get(new_final)

    def to_regex_arden(self):
        """
        Méthode 54 : conversion en utilisant le lemme d'Arden.

        On construit un système d'équations :
        R_i = somme(a_ij R_j) + epsilon si i est final.

        On élimine les variables une par une.
        """

        states = list(self.states)
        initial = self.initial_state

        # A[i][j] est le coefficient de R_j dans l'équation i.
        A = {
            state: {other: None for other in states}
            for state in states
        }

        # B[i] est la partie constante de l'équation i.
        B = {
            state: EPSILON if state in self.final_states else None
            for state in states
        }

        # Construction du système d'équations.
        for state in states:
            for symbol, destination in (
                self.transitions.get(state, {}).items()
            ):
                expression = _symbol_regex(symbol)

                A[state][destination] = _union(
                    A[state][destination],
                    expression,
                )

        # Élimination des variables sauf celle de l'état initial.
        for eliminated in states:
            if eliminated == initial:
                continue

            loop = _star(A[eliminated][eliminated])

            for state in states:
                if state == eliminated:
                    continue

                incoming = A[state][eliminated]

                if incoming is None:
                    continue

                factor = _concat(incoming, loop)

                # Mise à jour de la partie constante.
                B[state] = _union(
                    B[state],
                    _concat(factor, B[eliminated]),
                )

                # Mise à jour des autres coefficients.
                for other in states:
                    if other == eliminated:
                        continue

                    A[state][other] = _union(
                        A[state][other],
                        _concat(
                            factor,
                            A[eliminated][other],
                        ),
                    )

                A[state][eliminated] = None

        # Dernière équation :
        # R_initial = A_initial,initial R_initial + B_initial.
        # Application du lemme d'Arden.
        return _concat(
            _star(A[initial][initial]),
            B[initial],
        )
