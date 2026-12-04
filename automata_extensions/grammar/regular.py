from automata_extensions.grammar.derivation import DerivationMixin
from dataclasses import dataclass
from types import MappingProxyType
from typing import FrozenSet, Mapping, Tuple


Production = Tuple[str, ...]


@dataclass(frozen=True)
class RegularGrammar(DerivationMixin):
    """
    Représente une grammaire régulière à droite.

    Une production peut être :
        A -> epsilon       représentée par ()
        A -> a             représentée par ("a",)
        A -> aB            représentée par ("a", "B")
    """

    nonterminals: FrozenSet[str]
    terminals: FrozenSet[str]
    productions: Mapping[str, FrozenSet[Production]]
    start_symbol: str

    def __post_init__(self):
        """Normalise et vérifie les éléments de la grammaire."""

        nonterminals = frozenset(self.nonterminals)
        terminals = frozenset(self.terminals)

        if not nonterminals:
            raise ValueError("La grammaire doit avoir au moins un non-terminal.")

        if self.start_symbol not in nonterminals:
            raise ValueError("Le symbole initial doit être un non-terminal.")

        if nonterminals & terminals:
            raise ValueError("Terminaux et non-terminaux doivent être disjoints.")

        normalized = {}

        for nonterminal in nonterminals:
            rules = self.productions.get(nonterminal, frozenset())
            normalized_rules = frozenset(tuple(rule) for rule in rules)

            for rule in normalized_rules:
                if len(rule) > 2:
                    raise ValueError("Production régulière invalide.")

                if len(rule) == 1:
                    if rule[0] not in terminals:
                        raise ValueError("Le symbole doit être un terminal.")

                elif len(rule) == 2:
                    terminal, destination = rule

                    if terminal not in terminals:
                        raise ValueError("Le premier symbole doit être un terminal.")

                    if destination not in nonterminals:
                        raise ValueError(
                            "Le dernier symbole doit être un non-terminal."
                        )

            normalized[nonterminal] = normalized_rules

        unknown = set(self.productions) - nonterminals

        if unknown:
            raise ValueError("Une production utilise un non-terminal inconnu.")

        object.__setattr__(self, "nonterminals", nonterminals)
        object.__setattr__(self, "terminals", terminals)
        object.__setattr__(
            self,
            "productions",
            MappingProxyType(normalized),
        )

    @classmethod
    def from_automaton(cls, automaton):
        """
        Construit une grammaire régulière à partir d'un automate.

        Chaque état devient un non-terminal.
        Chaque transition devient une production.
        Chaque état final possède une production epsilon.
        """

        states = list(automaton.states)
        terminals = frozenset(automaton.input_symbols)

        names = {}
        index = 0

        for state in states:
            while f"N{index}" in terminals:
                index += 1

            names[state] = f"N{index}"
            index += 1

        nonterminals = frozenset(names.values())
        productions = {names[state]: set() for state in states}

        for state in states:
            source = names[state]

            for symbol, destination in automaton.transitions[state].items():
                productions[source].add((symbol, names[destination]))

            if state in automaton.final_states:
                productions[source].add(())

        return cls(
            nonterminals=nonterminals,
            terminals=terminals,
            productions=productions,
            start_symbol=names[automaton.initial_state],
        )

    def to_nfa(self):
        """
        Transforme la grammaire en automate non déterministe.

        Les productions epsilon rendent leur non-terminal final.
        Les productions A -> a créent un état final supplémentaire.
        """

        from automata_extensions.fa.nfa import ExtendedNFA

        states = set(self.nonterminals)
        transitions = {
            nonterminal: {}
            for nonterminal in self.nonterminals
        }
        final_states = set()

        has_terminal_only_rule = any(
            len(rule) == 1
            for rules in self.productions.values()
            for rule in rules
        )

        final_sink = object()

        if has_terminal_only_rule:
            states.add(final_sink)
            transitions[final_sink] = {}
            final_states.add(final_sink)

        for nonterminal, rules in self.productions.items():
            for rule in rules:
                if len(rule) == 0:
                    final_states.add(nonterminal)

                elif len(rule) == 1:
                    terminal = rule[0]
                    transitions[nonterminal].setdefault(
                        terminal, set()
                    ).add(final_sink)

                else:
                    terminal, destination = rule
                    transitions[nonterminal].setdefault(
                        terminal, set()
                    ).add(destination)

        return ExtendedNFA(
            states=states,
            input_symbols=set(self.terminals),
            transitions=transitions,
            initial_state=self.start_symbol,
            final_states=final_states,
        )
