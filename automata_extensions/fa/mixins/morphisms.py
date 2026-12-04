
"""Morphismes et quotients d'automates."""

from collections import defaultdict


class MorphismMixin:
    """Ajoute les opérations de morphisme d'automates."""

    def is_morphism_to(self, other, mapping):
        """
        Vérifie si mapping définit un morphisme vers other.

        Les alphabets doivent être identiques.
        L'état initial et les états finaux doivent être préservés.
        """

        if self.input_symbols != other.input_symbols:
            return False

        if set(mapping) != set(self.states):
            return False

        if not set(mapping.values()).issubset(other.states):
            return False

        if mapping[self.initial_state] != other.initial_state:
            return False

        for state in self.states:
            image = mapping[state]

            if (state in self.final_states) != (
                image in other.final_states
            ):
                return False

            for symbol in self.input_symbols:
                destination = self.transitions.get(
                    state, {}
                ).get(symbol)

                other_destination = other.transitions.get(
                    image, {}
                ).get(symbol)

                if destination is None:
                    if other_destination is not None:
                        return False
                else:
                    if other_destination is None:
                        return False

                    if mapping[destination] != other_destination:
                        return False

        return True

    def morphism_image(self, mapping):
        """
        Retourne l'image des états par une application.

        Lève ValueError si mapping ne couvre pas tous les états.
        """

        if set(mapping) != set(self.states):
            raise ValueError(
                "Le morphisme doit définir une image pour chaque état."
            )

        return frozenset(mapping.values())

    def quotient_by_morphism(self, mapping):
        """
        Construit l'automate quotient en fusionnant les états
        ayant la même image.

        Les transitions doivent être compatibles avec la fusion.
        """

        if set(mapping) != set(self.states):
            raise ValueError(
                "Le morphisme doit couvrir tous les états."
            )

        classes = defaultdict(set)

        for state, image in mapping.items():
            classes[image].add(state)

        for image, members in classes.items():
            if len({
                state in self.final_states
                for state in members
            }) > 1:
                raise ValueError(
                    "Impossible de fusionner des états "
                    "finaux et non finaux."
                )

        transitions = {
            image: {}
            for image in classes
        }

        final_states = set()

        for image, members in classes.items():
            representative = next(iter(members))

            if representative in self.final_states:
                final_states.add(image)

            for symbol in self.input_symbols:
                destinations = set()

                for state in members:
                    destination = self.transitions.get(
                        state, {}
                    ).get(symbol)

                    if destination is not None:
                        destinations.add(mapping[destination])

                if len(destinations) > 1:
                    raise ValueError(
                        "La fusion ne respecte pas les transitions."
                    )

                if destinations:
                    transitions[image][symbol] = next(
                        iter(destinations)
                    )

        return self.__class__(
            states=set(classes),
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=mapping[self.initial_state],
            final_states=final_states,
            allow_partial=True,
        )
