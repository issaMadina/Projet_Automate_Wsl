
class GrammarMixin:
    """Ajoute les conversions entre automates et grammaires régulières."""

    def to_regular_grammar(self):
        """Convertit cet automate en grammaire régulière."""

        from automata_extensions.grammar.regular import RegularGrammar

        return RegularGrammar.from_automaton(self)

    @classmethod
    def from_regular_grammar(cls, grammar):
        """Construit un automate déterministe depuis une grammaire régulière."""

        nfa = grammar.to_nfa()
        return cls.from_nfa(nfa)
