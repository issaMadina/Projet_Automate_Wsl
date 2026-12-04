
from automata.fa.nfa import NFA


class ExtendedNFA(NFA):
    """Automate non déterministe étendu."""

    def accepts_word(self, mot: str) -> bool:
        return self.accepts_input(mot)

    @classmethod
    def from_regex(cls, regex: str, input_symbols=None):
        """
        Construit un AFN à partir d'une expression régulière
        en utilisant la construction de Thompson.
        """

        automate = NFA.from_regex(
            regex,
            input_symbols=input_symbols,
        )

        return cls(
            states=set(automate.states),
            input_symbols=set(automate.input_symbols),
            transitions={
                state: {
                    symbol: set(destinations)
                    for symbol, destinations
                    in automate.transitions[state].items()
                }
                for state in automate.states
            },
            initial_state=automate.initial_state,
            final_states=set(automate.final_states),
        )

