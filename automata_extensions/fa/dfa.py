from automata_extensions.fa.mixins.syntactic_monoid import (
    SyntacticMonoidMixin,
)
from automata_extensions.fa.mixins.morphisms import MorphismMixin
from automata_extensions.fa.mixins.residual import ResidualMixin
from automata_extensions.fa.mixins.myhill_nerode import MyhillNerodeMixin
from automata.fa.dfa import DFA

from automata_extensions.fa.mixins.analyse import AnalyseMixin
from automata_extensions.fa.mixins.operations import OperationsMixin
from automata_extensions.fa.mixins.grammar import GrammarMixin
from automata_extensions.fa.regex_conversion import RegexConversionMixin

class ExtendedDFA(
    OperationsMixin,
    AnalyseMixin,
    RegexConversionMixin,
    GrammarMixin,
    MyhillNerodeMixin,
    ResidualMixin,
    MorphismMixin,
    SyntacticMonoidMixin,
    DFA,
):
    """Automate déterministe avec des algorithmes supplémentaires."""

    @classmethod
    def from_nfa(cls, nfa):
        """Transforme un AFN en AFD par construction des sous-ensembles."""

        automate = DFA.from_nfa(nfa)

        return cls(
            states=set(automate.states),
            input_symbols=set(automate.input_symbols),
            transitions={
                state: dict(automate.transitions[state])
                for state in automate.states
            },
            initial_state=automate.initial_state,
            final_states=set(automate.final_states),
            allow_partial=True,
        )

