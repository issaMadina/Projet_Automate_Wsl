from automata_extensions.fa.nfa import ExtendedNFA
from collections import deque

from automata.fa.dfa import DFA


class OperationsMixin:
    """Opérations entre automates déterministes."""

    def _product_operation(self, other, operation):
        """
        Construit l'automate produit correspondant à
        l'union, l'intersection ou la différence.

        Les transitions absentes sont traitées comme
        des transitions vers un état puits implicite.
        """

        if not isinstance(other, DFA):
            raise TypeError("other doit être un automate DFA.")

        if operation not in {"union", "intersection", "difference"}:
            raise ValueError("Opération inconnue.")

        # Alphabet commun aux deux automates.
        alphabet = set(self.input_symbols) | set(other.input_symbols)

        # État puits interne, distinct des états des automates.
        puits = object()

        initial = (self.initial_state, other.initial_state)

        # Seuls les états produits accessibles seront construits.
        etats = {initial}
        transitions = {}
        file = deque([initial])

        def est_final(etat):
            gauche, droite = etat

            gauche_final = (
                gauche is not puits and gauche in self.final_states
            )
            droite_final = (
                droite is not puits and droite in other.final_states
            )

            if operation == "union":
                return gauche_final or droite_final

            if operation == "intersection":
                return gauche_final and droite_final

            return gauche_final and not droite_final

        finaux = set()

        while file:
            courant = file.popleft()
            gauche, droite = courant

            transitions[courant] = {}

            if est_final(courant):
                finaux.add(courant)

            for symbole in alphabet:

                # Calculer la destination dans le premier automate.
                if gauche is puits:
                    suivant_gauche = puits
                else:
                    suivant_gauche = self.transitions.get(
                        gauche, {}
                    ).get(symbole, puits)

                # Calculer la destination dans le second automate.
                if droite is puits:
                    suivant_droite = puits
                else:
                    suivant_droite = other.transitions.get(
                        droite, {}
                    ).get(symbole, puits)

                suivant = (suivant_gauche, suivant_droite)

                # Si les deux automates sont dans leur état puits,
                # cette transition ne peut mener à aucun état final.
                if suivant_gauche is puits and suivant_droite is puits:
                    continue

                transitions[courant][symbole] = suivant

                if suivant not in etats:
                    etats.add(suivant)
                    file.append(suivant)

        return type(self)(
            states=etats,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=initial,
            final_states=finaux,
            allow_partial=True,
        )

    # --------------------------------------------------
    # 42. UNION
    # --------------------------------------------------

    def union(self, other):
        """
        Construit un automate reconnaissant L(A) union L(B).
        """
        return self._product_operation(other, "union")

    # --------------------------------------------------
    # 43. INTERSECTION
    # --------------------------------------------------

    def intersection(self, other):
        """
        Construit un automate reconnaissant L(A) inter L(B).
        """
        return self._product_operation(other, "intersection")

    # --------------------------------------------------
    # 44. DIFFERENCE
    # --------------------------------------------------

    def difference(self, other):
        """
        Construit un automate reconnaissant L(A) - L(B).
        """
        return self._product_operation(other, "difference")
  
    # --------------------------------------------------
    # 45. CONCATENATION
    # --------------------------------------------------

    
    def concatenate(self, other):
        """Calcule la concaténation de deux automates déterministes."""

        map_a = {
            state: f"__CONCAT_A_{i}__"
            for i, state in enumerate(self.states)
        }
        map_b = {
            state: f"__CONCAT_B_{i}__"
            for i, state in enumerate(other.states)
        }

        states = set(map_a.values()) | set(map_b.values())
        transitions = {state: {} for state in states}

        input_symbols = set(self.input_symbols) | set(other.input_symbols)

        for state in self.states:
            new_state = map_a[state]

            for symbol, destination in self.transitions.get(state, {}).items():
                transitions[new_state][symbol] = {map_a[destination]}

        for state in other.states:
            new_state = map_b[state]

            for symbol, destination in other.transitions.get(state, {}).items():
                transitions[new_state][symbol] = {map_b[destination]}

        for final_state in self.final_states:
            transitions[map_a[final_state]].setdefault("", set()).add(
                map_b[other.initial_state]
            )

        return ExtendedNFA(
            states=states,
            input_symbols=input_symbols,
            transitions=transitions,
            initial_state=map_a[self.initial_state],
            final_states={map_b[state] for state in other.final_states},
        )

    def kleene_star(self):
        """Calcule l'étoile de Kleene d'un automate déterministe."""

        map_states = {
            state: f"__STAR_STATE_{i}__"
            for i, state in enumerate(self.states)
        }

        new_initial = "__STAR_INITIAL__"

        states = set(map_states.values())
        states.add(new_initial)

        transitions = {state: {} for state in states}

        for state in self.states:
            new_state = map_states[state]

            for symbol, destination in self.transitions.get(state, {}).items():
                transitions[new_state][symbol] = {map_states[destination]}

        transitions[new_initial][""] = {map_states[self.initial_state]}

        for final_state in self.final_states:
            transitions[map_states[final_state]].setdefault("", set()).add(
                map_states[self.initial_state]
            )

        final_states = {new_initial}
        final_states.update(
            map_states[state] for state in self.final_states
        )

        return ExtendedNFA(
            states=states,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=new_initial,
            final_states=final_states,
        )

   
    def left_quotient(self, word: str):
        """Construit le quotient à gauche de l'automate par un mot."""

        # Trouver l'état atteint après lecture du mot.
        current = self.initial_state

        for symbol in word:
            destination = self.transitions.get(current, {}).get(symbol)

            if destination is None:
                return type(self)(
                    states={self.initial_state},
                    input_symbols=set(self.input_symbols),
                    transitions={self.initial_state: {}},
                    initial_state=self.initial_state,
                    final_states=set(),
                    allow_partial=True,
                )

            current = destination

        # Construire les états accessibles depuis cet état.
        reachable = {current}
        queue = deque([current])

        while queue:
            state = queue.popleft()

            for destination in self.transitions.get(state, {}).values():
                if destination not in reachable:
                    reachable.add(destination)
                    queue.append(destination)

        # Conserver uniquement les transitions entre états accessibles.
        transitions = {state: {} for state in reachable}

        for state in reachable:
            for symbol, destination in self.transitions.get(state, {}).items():
                if destination in reachable:
                    transitions[state][symbol] = destination

        return type(self)(
            states=reachable,
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=current,
            final_states=self.final_states & reachable,
            allow_partial=True,
        )

    def right_quotient(self, word: str):
        """Construit le quotient à droite via l'automate renversé."""

        # On part des états finaux de l'automate.
        predecessors = set(self.final_states)

        # On remonte les transitions en lisant le mot à l'envers.
        for symbol in reversed(word):
            predecessors = {
                state
                for state in self.states
                if self.transitions.get(state, {}).get(symbol)
                in predecessors
            }

        transitions = {
            state: dict(self.transitions.get(state, {}))
            for state in self.states
        }

        return type(self)(
            states=set(self.states),
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=predecessors,
            allow_partial=True,
        )

    
    def brzozowski_derivative(self, word: str):
        """
        Calcule la dérivée de Brzozowski par un mot.

        La dérivée correspond au quotient à gauche du langage
        par le mot fourni.
        """
        return self.left_quotient(word)

    def brzozowski_automaton(self):
        """
        Construit l'automate de Brzozowski :
        renversement, déterminisation, renversement,
        déterminisation et minimisation.
        """

        def reverse_as_nfa(automaton):
            new_initial = object()

            states = set(automaton.states)
            states.add(new_initial)

            transitions = {
                state: {} for state in states
            }

            # Inverser toutes les transitions.
            for state in automaton.states:
                for symbol, destination in (
                    automaton.transitions.get(state, {}).items()
                ):
                    transitions[destination].setdefault(
                        symbol, set()
                    ).add(state)

            # Le nouvel état initial rejoint les anciens états finaux.
            transitions[new_initial][""] = set(
                automaton.final_states
            )

            return ExtendedNFA(
                states=states,
                input_symbols=set(automaton.input_symbols),
                transitions=transitions,
                initial_state=new_initial,
                final_states={automaton.initial_state},
            )

        # Première étape : renverser l'automate.
        reverse_1 = reverse_as_nfa(self)

        # Deuxième étape : déterminiser.
        dfa_1 = DFA.from_nfa(reverse_1)

        # Troisième étape : renverser une deuxième fois.
        reverse_2 = reverse_as_nfa(dfa_1)

        # Quatrième étape : déterminiser.
        dfa_2 = DFA.from_nfa(reverse_2)

        # Cinquième étape : minimiser.
        minimized = dfa_2.minify()

        return type(self)(
            states=set(minimized.states),
            input_symbols=set(minimized.input_symbols),
            transitions={
                state: dict(minimized.transitions.get(state, {}))
                for state in minimized.states
            },
            initial_state=minimized.initial_state,
            final_states=set(minimized.final_states),
            allow_partial=True,
        )

    def brzozowski_derivative(self, word: str):
        """
        Calcule la dérivée de Brzozowski par un mot.

        La dérivée correspond au quotient à gauche du langage
        par le mot fourni.
        """
        return self.left_quotient(word)

    def brzozowski_automaton(self):
        """
        Construit l'automate de Brzozowski :
        renversement, déterminisation, renversement,
        déterminisation et minimisation.
        """

        def reverse_as_nfa(automaton):
            new_initial = object()

            states = set(automaton.states)
            states.add(new_initial)

            transitions = {
                state: {} for state in states
            }

            # Inverser toutes les transitions.
            for state in automaton.states:
                for symbol, destination in (
                    automaton.transitions.get(state, {}).items()
                ):
                    transitions[destination].setdefault(
                        symbol, set()
                    ).add(state)

            # Le nouvel état initial rejoint les anciens états finaux.
            transitions[new_initial][""] = set(
                automaton.final_states
            )

            return ExtendedNFA(
                states=states,
                input_symbols=set(automaton.input_symbols),
                transitions=transitions,
                initial_state=new_initial,
                final_states={automaton.initial_state},
            )

        # Première étape : renverser l'automate.
        reverse_1 = reverse_as_nfa(self)

        # Deuxième étape : déterminiser.
        dfa_1 = DFA.from_nfa(reverse_1)

        # Troisième étape : renverser une deuxième fois.
        reverse_2 = reverse_as_nfa(dfa_1)

        # Quatrième étape : déterminiser.
        dfa_2 = DFA.from_nfa(reverse_2)

        # Cinquième étape : minimiser.
        minimized = dfa_2.minify()

        return type(self)(
            states=set(minimized.states),
            input_symbols=set(minimized.input_symbols),
            transitions={
                state: dict(minimized.transitions.get(state, {}))
                for state in minimized.states
            },
            initial_state=minimized.initial_state,
            final_states=set(minimized.final_states),
            allow_partial=True,
        )

