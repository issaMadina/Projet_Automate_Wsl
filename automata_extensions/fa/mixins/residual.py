
"""Construction des automates résiduels."""

from collections import deque


class ResidualMixin:
    """Ajoute la construction de l'automate résiduel."""

    def residual_automaton(self):
        """
        Construit l'automate résiduel du langage reconnu.

        Chaque état représente un quotient à gauche distinct.
        Les quotients sont représentés par des ensembles d'états
        de l'automate déterministe d'origine.

        Les états inaccessibles sont ignorés.
        """

        initial = frozenset({self.initial_state})
        states = {initial}
        transitions = {}
        final_states = set()

        queue = deque([initial])

        while queue:
            residual = queue.popleft()

            # Un quotient est final s'il contient un état final.
            if residual & self.final_states:
                final_states.add(residual)

            transitions[residual] = {}

            for symbol in self.input_symbols:
                destinations = set()

                for state in residual:
                    destination = self.transitions.get(
                        state, {}
                    ).get(symbol)

                    if destination is not None:
                        destinations.add(destination)

                next_residual = frozenset(destinations)

                if next_residual not in states:
                    states.add(next_residual)
                    queue.append(next_residual)

                transitions[residual][symbol] = next_residual

        # On construit un AFD complet.
        return self.__class__(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=initial,
            final_states=final_states,
        )

    def left_quotient_states(self, word):
        """
        Retourne le quotient à gauche associé à un mot.

        Le quotient est représenté par un ensemble d'états
        de l'automate d'origine.
        """

        current = self.initial_state

        for symbol in word:
            if symbol not in self.input_symbols:
                raise ValueError(f"Symbole inconnu : {symbol}")

            current = self.transitions.get(
                current, {}
            ).get(symbol)

            if current is None:
                return frozenset()

        return frozenset({current})

    def residual_count(self):
        """Retourne le nombre de quotients accessibles distincts."""

        return len(self.residual_automaton().states)

