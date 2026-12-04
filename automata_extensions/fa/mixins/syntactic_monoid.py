
from collections import deque
from typing import Dict, FrozenSet, List, Set, Tuple

from automata_extensions.fa.syntactic_monoid import (
    SyntacticMonoid,
    Transformation,
)


class SyntacticMonoidMixin:
    """Méthodes de construction du monoïde syntaxique."""

    def syntactic_monoid(self) -> SyntacticMonoid:
        """Construit le monoïde syntaxique du langage reconnu.

        L'automate est d'abord rendu complet sur ses états accessibles,
        puis minimisé par raffinement de partitions.

        Les transformations induites par les lettres sont ensuite
        composées pour obtenir le monoïde engendré.
        """
        alphabet = tuple(sorted(self.input_symbols, key=repr))
        sink = object()

        # Construction de la partie accessible et complétion.
        reachable: List[object] = []
        seen: Set[object] = set()
        queue = deque([self.initial_state])

        transitions: Dict[object, Dict[str, object]] = {}

        while queue:
            state = queue.popleft()

            if state in seen:
                continue

            seen.add(state)
            reachable.append(state)
            transitions[state] = {}

            for symbol in alphabet:
                destination = self.transitions.get(
                    state, {}
                ).get(symbol, sink)

                transitions[state][symbol] = destination

                if destination not in seen:
                    queue.append(destination)

        # Le puits est ajouté seulement s'il est accessible.
        if sink in seen:
            transitions[sink] = {
                symbol: sink for symbol in alphabet
            }

        final_states = set(self.final_states)

        # Partition initiale : états finaux et non finaux.
        final_block = set(reachable) & final_states
        nonfinal_block = set(reachable) - final_states

        blocks = [
            block
            for block in (final_block, nonfinal_block)
            if block
        ]

        # Raffinement jusqu'à stabilisation.
        while True:
            block_index = {
                state: index
                for index, block in enumerate(blocks)
                for state in block
            }

            groups = {}

            for state in reachable:
                signature = (
                    state in final_states,
                    tuple(
                        block_index[transitions[state][symbol]]
                        for symbol in alphabet
                    ),
                )

                groups.setdefault(signature, set()).add(state)

            refined = list(groups.values())

            if {
                frozenset(block) for block in refined
            } == {
                frozenset(block) for block in blocks
            }:
                blocks = refined
                break

            blocks = refined

        # Chaque classe devient un état de l'automate minimal.
        block_index = {
            state: index
            for index, block in enumerate(blocks)
            for state in block
        }

        state_count = len(blocks)
        identity = tuple(range(state_count))

        # Transformation associée à chaque lettre.
        generators = []

        for symbol in alphabet:
            transformation = []

            for block in blocks:
                representative = next(iter(block))
                destination = transitions[representative][symbol]
                transformation.append(block_index[destination])

            generators.append(
                (symbol, tuple(transformation))
            )

        # Fermeture des générateurs par composition.
        elements = {identity}
        pending = [identity]

        while pending:
            current = pending.pop()

            for _, generator in generators:
                composed = tuple(
                    generator[current[index]]
                    for index in range(state_count)
                )

                if composed not in elements:
                    elements.add(composed)
                    pending.append(composed)

        return SyntacticMonoid(
            state_count=state_count,
            alphabet=alphabet,
            elements=frozenset(elements),
            identity=identity,
            generators=tuple(generators),
        )
