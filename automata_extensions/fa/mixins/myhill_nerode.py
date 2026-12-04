
"""Calcul des classes de Myhill-Nerode."""

from collections import deque


class MyhillNerodeMixin:
    """Ajoute l'analyse des classes de Myhill-Nerode."""

    def myhill_nerode_classes(self):
        """
        Calcule les classes d'équivalence des états.

        Deux états sont équivalents s'ils acceptent exactement
        les mêmes suffixes.

        Retourne un ensemble de frozensets d'états.
        """

        states = set(self.states)
        alphabet = set(self.input_symbols)

        # Complétion virtuelle de l'automate.
        sink = object()
        complete_states = states | {sink}

        def transition(state, symbol):
            if state == sink:
                return sink

            return self.transitions.get(state, {}).get(symbol, sink)

        # Initialisation : états finaux et non finaux.
        final_states = set(self.final_states)
        non_final_states = states - final_states

        partitions = []

        if final_states:
            partitions.append(final_states)

        if non_final_states or sink not in final_states:
            partitions.append(non_final_states | {sink})

        # Raffinement des partitions.
        changed = True

        while changed:
            changed = False
            new_partitions = []

            for partition in partitions:
                groups = {}

                for state in partition:
                    signature = []

                    for symbol in sorted(alphabet):
                        destination = transition(state, symbol)

                        destination_group = next(
                            index
                            for index, group in enumerate(partitions)
                            if destination in group
                        )

                        signature.append(destination_group)

                    key = tuple(signature)
                    groups.setdefault(key, set()).add(state)

                new_partitions.extend(groups.values())

                if len(groups) > 1:
                    changed = True

            partitions = new_partitions

        # On retire l'état fictif.
        result = []

        for partition in partitions:
            real_states = partition & states

            if real_states:
                result.append(frozenset(real_states))

        return frozenset(result)

    def myhill_nerode_class_of(self, state):
        """Retourne la classe d'équivalence d'un état."""

        if state not in self.states:
            raise ValueError("État inconnu.")

        for equivalence_class in self.myhill_nerode_classes():
            if state in equivalence_class:
                return equivalence_class

        raise RuntimeError("Classe d'équivalence introuvable.")

    def is_minimal(self):
        """Indique si l'automate est minimal."""

        return len(self.myhill_nerode_classes()) == len(self.states)
