
from dataclasses import dataclass
from typing import FrozenSet, Tuple


Transformation = Tuple[int, ...]


@dataclass(frozen=True)
class SyntacticMonoid:
    """Représentation finie du monoïde syntaxique d'un langage."""

    state_count: int
    alphabet: Tuple[str, ...]
    elements: FrozenSet[Transformation]
    identity: Transformation
    generators: Tuple[Tuple[str, Transformation], ...]

    @property
    def order(self) -> int:
        """Retourne le nombre d'éléments du monoïde."""
        return len(self.elements)

    def multiply(
        self,
        left: Transformation,
        right: Transformation,
    ) -> Transformation:
        """Compose deux transformations dans l'ordre de lecture des mots.

        Le résultat représente la lecture du mot correspondant à
        left, puis du mot correspondant à right.
        """
        if left not in self.elements or right not in self.elements:
            raise ValueError("Transformation absente du monoïde.")

        return tuple(right[left[index]] for index in range(self.state_count))

    def power(
        self,
        element: Transformation,
        exponent: int,
    ) -> Transformation:
        """Calcule une puissance entière positive ou nulle."""
        if element not in self.elements:
            raise ValueError("Transformation absente du monoïde.")

        if exponent < 0:
            raise ValueError("L'exposant doit être positif ou nul.")

        result = self.identity
        base = element
        n = exponent

        while n:
            if n % 2:
                result = self.multiply(result, base)

            base = self.multiply(base, base)
            n //= 2

        return result

    @property
    def is_commutative(self) -> bool:
        """Indique si le monoïde est commutatif."""
        return all(
            self.multiply(left, right)
            == self.multiply(right, left)
            for left in self.elements
            for right in self.elements
        )

