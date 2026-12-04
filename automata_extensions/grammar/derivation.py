
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional, Tuple


@dataclass(frozen=True)
class DerivationNode:
    """Représente un nœud dans un arbre de dérivation."""

    symbol: str
    children: Tuple["DerivationNode", ...] = ()
    production: Optional[Tuple[str, ...]] = None


class DerivationMixin:
    """Ajoute la construction des arbres de dérivation."""

    def derivation_trees(self, word: str) -> Tuple[DerivationNode, ...]:
        """
        Construit tous les arbres de dérivation du mot donné.

        Retourne un tuple vide si le mot n'appartient pas au langage.
        """

        if not isinstance(word, str):
            raise TypeError("Le mot doit être une chaîne de caractères.")

        @lru_cache(maxsize=None)
        def build(nonterminal, position):
            trees = []

            for rule in self.productions[nonterminal]:

                # Production epsilon : A -> epsilon
                if len(rule) == 0:
                    if position == len(word):
                        epsilon = DerivationNode("ε")
                        trees.append(
                            DerivationNode(
                                symbol=nonterminal,
                                children=(epsilon,),
                                production=rule,
                            )
                        )

                # Production terminale : A -> a
                elif len(rule) == 1:
                    terminal = rule[0]

                    if (
                        position < len(word)
                        and word[position] == terminal
                        and position + 1 == len(word)
                    ):
                        leaf = DerivationNode(terminal)

                        trees.append(
                            DerivationNode(
                                symbol=nonterminal,
                                children=(leaf,),
                                production=rule,
                            )
                        )

                # Production : A -> aB
                else:
                    terminal, destination = rule

                    if (
                        position < len(word)
                        and word[position] == terminal
                    ):
                        subtrees = build(destination, position + 1)

                        for subtree in subtrees:
                            leaf = DerivationNode(terminal)

                            trees.append(
                                DerivationNode(
                                    symbol=nonterminal,
                                    children=(leaf, subtree),
                                    production=rule,
                                )
                            )

            return tuple(trees)

        return build(self.start_symbol, 0)

    def derivation_tree(self, word: str) -> Optional[DerivationNode]:
        """
        Retourne le premier arbre de dérivation du mot.

        Retourne None si aucune dérivation n'existe.
        """

        trees = self.derivation_trees(word)

        return trees[0] if trees else None
