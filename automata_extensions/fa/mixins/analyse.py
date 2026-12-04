
from collections import deque
from typing import FrozenSet, Hashable, Optional, Tuple


class AnalyseMixin:
    """Algorithmes d'analyse et de parcours des automates."""

    # --------------------------------------------------
    # 1. PARCOURS EN PROFONDEUR ITERATIF
    # --------------------------------------------------

    def dfs_iterative(self) -> FrozenSet[Hashable]:
        visites = set()
        pile = [self.initial_state]

        while pile:
            etat = pile.pop()

            if etat not in visites:
                visites.add(etat)

                for suivant in self.transitions[etat].values():
                    if suivant not in visites:
                        pile.append(suivant)

        return frozenset(visites)

    # --------------------------------------------------
    # 2. PARCOURS EN PROFONDEUR RECURSIF
    # --------------------------------------------------

    def dfs_recursive(self) -> FrozenSet[Hashable]:
        visites = set()

        def parcourir(etat):
            if etat not in visites:
                visites.add(etat)

                for suivant in self.transitions[etat].values():
                    parcourir(suivant)

        parcourir(self.initial_state)
        return frozenset(visites)

    # --------------------------------------------------
    # 3. PARCOURS EN LARGEUR
    # --------------------------------------------------

    def bfs(self) -> FrozenSet[Hashable]:
        visites = {self.initial_state}
        file = deque([self.initial_state])

        while file:
            etat = file.popleft()

            for suivant in self.transitions[etat].values():
                if suivant not in visites:
                    visites.add(suivant)
                    file.append(suivant)

        return frozenset(visites)

    # --------------------------------------------------
    # 4. ETATS ACCESSIBLES
    # --------------------------------------------------

    def accessible_states(self) -> FrozenSet[Hashable]:
        return self.dfs_iterative()

    # --------------------------------------------------
    # 5. VERIFIER SI UN ETAT EST ACCESSIBLE
    # --------------------------------------------------

    def is_accessible(self, etat: Hashable) -> bool:
        return etat in self.accessible_states()

    # --------------------------------------------------
    # 6. ETATS COACCESSIBLES
    # --------------------------------------------------

    def coaccessible_states(self) -> FrozenSet[Hashable]:
        predecesseurs = {etat: set() for etat in self.states}

        for etat, transitions in self.transitions.items():
            for suivant in transitions.values():
                predecesseurs[suivant].add(etat)

        visites = set(self.final_states)
        pile = list(self.final_states)

        while pile:
            etat = pile.pop()

            for precedent in predecesseurs[etat]:
                if precedent not in visites:
                    visites.add(precedent)
                    pile.append(precedent)

        return frozenset(visites)

    # --------------------------------------------------
    # 7. VERIFIER SI UN ETAT EST COACCESSIBLE
    # --------------------------------------------------

    def is_coaccessible(self, etat: Hashable) -> bool:
        return etat in self.coaccessible_states()

    # --------------------------------------------------
    # 8. ETATS UTILES
    # --------------------------------------------------

    def useful_states(self) -> FrozenSet[Hashable]:
        accessibles = self.accessible_states()
        coaccessibles = self.coaccessible_states()

        return frozenset(accessibles & coaccessibles)

    # --------------------------------------------------
    # 9. VERIFIER SI UN AUTOMATE EST ELAGUE
    # --------------------------------------------------

    def is_trimmed(self) -> bool:
        return self.useful_states() == self.states

    # --------------------------------------------------
    # 10. CONSTRUIRE UN AUTOMATE ELAGUE
    # --------------------------------------------------

    def trim(self):
        etats_utiles = self.useful_states()

        if not etats_utiles:
            raise ValueError(
                "Impossible de construire un automate elague vide."
            )

        transitions_utiles = {
            etat: {
                symbole: destination
                for symbole, destination in self.transitions[etat].items()
                if destination in etats_utiles
            }
            for etat in etats_utiles
        }

        return self.__class__(
            states=etats_utiles,
            input_symbols=self.input_symbols,
            transitions=transitions_utiles,
            initial_state=self.initial_state,
            final_states=self.final_states & etats_utiles,
            allow_partial=True,
        )

    # --------------------------------------------------
    # 11. COMPOSANTES FORTEMENT CONNEXES (TARJAN)
    # --------------------------------------------------

    def strongly_connected_components(
        self,
    ) -> FrozenSet[FrozenSet[Hashable]]:

        indice = 0
        indices = {}
        lowlinks = {}
        pile = []
        dans_pile = set()
        composantes = set()

        def visiter(etat):
            nonlocal indice

            indices[etat] = indice
            lowlinks[etat] = indice
            indice += 1

            pile.append(etat)
            dans_pile.add(etat)

            for suivant in self.transitions[etat].values():

                if suivant not in indices:
                    visiter(suivant)

                    lowlinks[etat] = min(
                        lowlinks[etat],
                        lowlinks[suivant],
                    )

                elif suivant in dans_pile:
                    lowlinks[etat] = min(
                        lowlinks[etat],
                        indices[suivant],
                    )

            if lowlinks[etat] == indices[etat]:
                composante = set()

                while True:
                    sommet = pile.pop()
                    dans_pile.remove(sommet)
                    composante.add(sommet)

                    if sommet == etat:
                        break

                composantes.add(frozenset(composante))

        for etat in self.states:
            if etat not in indices:
                visiter(etat)

        return frozenset(composantes)

    # --------------------------------------------------
    # 12. DETECTER UN CYCLE
    # --------------------------------------------------

    def has_cycle(self) -> bool:
        visites = set()
        en_cours = set()

        def parcourir(etat):
            visites.add(etat)
            en_cours.add(etat)

            for suivant in self.transitions[etat].values():

                if suivant in en_cours:
                    return True

                if suivant not in visites:
                    if parcourir(suivant):
                        return True

            en_cours.remove(etat)
            return False

        for etat in self.states:
            if etat not in visites:
                if parcourir(etat):
                    return True

        return False

    # --------------------------------------------------
    # 13. DETECTER UN CYCLE DEPUIS UN ETAT
    # --------------------------------------------------

    def has_cycle_from(self, etat: Hashable) -> bool:
        if etat not in self.states:
            raise ValueError(
                f"L'etat {etat!r} n'appartient pas a l'automate."
            )

        visites = set()
        en_cours = set()

        def parcourir(sommet):
            visites.add(sommet)
            en_cours.add(sommet)

            for suivant in self.transitions[sommet].values():

                if suivant in en_cours:
                    return True

                if suivant not in visites:
                    if parcourir(suivant):
                        return True

            en_cours.remove(sommet)
            return False

        return parcourir(etat)

    # ==================================================
    # NOUVEAUX ALGORITHMES
    # ==================================================

    # --------------------------------------------------
    # 14. ETATS ACCESSIBLES DEPUIS UN ETAT QUELCONQUE
    # --------------------------------------------------

    def reachable_from(
        self,
        etat: Hashable,
    ) -> FrozenSet[Hashable]:

        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        visites = {etat}
        file = deque([etat])

        while file:
            courant = file.popleft()

            for suivant in self.transitions[courant].values():
                if suivant not in visites:
                    visites.add(suivant)
                    file.append(suivant)

        return frozenset(visites)

    # --------------------------------------------------
    # 15. PLUS COURT CHEMIN ENTRE DEUX ETATS
    # --------------------------------------------------

    def shortest_path(
        self,
        depart: Hashable,
        arrivee: Hashable,
    ) -> Optional[Tuple[Hashable, ...]]:

        if depart not in self.states:
            raise ValueError(f"Etat de depart inconnu : {depart!r}")

        if arrivee not in self.states:
            raise ValueError(f"Etat d'arrivee inconnu : {arrivee!r}")

        file = deque([(depart, (depart,))])
        visites = {depart}

        while file:
            courant, chemin = file.popleft()

            if courant == arrivee:
                return chemin

            for suivant in self.transitions[courant].values():
                if suivant not in visites:
                    visites.add(suivant)
                    nouveau_chemin = chemin + (suivant,)
                    file.append((suivant, nouveau_chemin))

        return None

    # --------------------------------------------------
    # 16. PLUS COURT MOT POUR ATTEINDRE UN ETAT
    # --------------------------------------------------

    def shortest_word_to_state(
        self,
        etat: Hashable,
    ) -> Optional[str]:

        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        # Chaque element contient :
        # (etat courant, mot utilise)
        file = deque([(self.initial_state, "")])
        visites = {self.initial_state}

        while file:
            courant, mot = file.popleft()

            if courant == etat:
                return mot

            for symbole, suivant in self.transitions[courant].items():
                if suivant not in visites:
                    visites.add(suivant)
                    nouveau_mot = mot + symbole
                    file.append((suivant, nouveau_mot))

        return None

    # --------------------------------------------------
    # 17. DISTANCE MINIMALE VERS UN ETAT FINAL
    # --------------------------------------------------

    def distance_to_final(
        self,
        etat: Hashable,
    ) -> Optional[int]:

        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        visites = {etat}
        file = deque([(etat, 0)])

        while file:
            courant, distance = file.popleft()

            if courant in self.final_states:
                return distance

            for suivant in self.transitions[courant].values():
                if suivant not in visites:
                    visites.add(suivant)
                    file.append((suivant, distance + 1))

        return None

    # --------------------------------------------------
    # 18. DETECTER UN ETAT MORT
    # --------------------------------------------------

    def is_dead_state(self, etat: Hashable) -> bool:

        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        return etat not in self.coaccessible_states()
     
    
    # --------------------------------------------------
    # 19. SUCCESSEURS D'UN ETAT
    # --------------------------------------------------

    def successors(self, etat: Hashable) -> FrozenSet[Hashable]:
        """
        Renvoie les états atteignables directement depuis etat.
        Les doublons sont supprimés.
        """
        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        return frozenset(self.transitions[etat].values())

    # --------------------------------------------------
    # 20. PREDECESSEURS D'UN ETAT
    # --------------------------------------------------

    def predecessors(self, etat: Hashable) -> FrozenSet[Hashable]:
        """
        Renvoie les états possédant au moins une transition
        vers l'état donné.
        """
        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        resultat = set()

        for source, transitions in self.transitions.items():
            if etat in transitions.values():
                resultat.add(source)

        return frozenset(resultat)

    # --------------------------------------------------
    # 21. DEGRE SORTANT
    # --------------------------------------------------

    def out_degree(self, etat: Hashable) -> int:
        """
        Nombre de transitions sortantes de l'état.
        """
        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        return len(self.transitions[etat])

    # --------------------------------------------------
    # 22. DEGRE ENTRANT
    # --------------------------------------------------

    def in_degree(self, etat: Hashable) -> int:
        """
        Nombre de transitions entrantes vers l'état.
        Plusieurs symboles provenant du même état
        sont comptés séparément.
        """
        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        compteur = 0

        for transitions in self.transitions.values():
            for destination in transitions.values():
                if destination == etat:
                    compteur += 1

        return compteur

    # --------------------------------------------------
    # 23. DEGRE TOTAL
    # --------------------------------------------------

    def degree(self, etat: Hashable) -> int:
        """
        Somme du degré entrant et du degré sortant.
        """
        return self.in_degree(etat) + self.out_degree(etat)

   
    # --------------------------------------------------
    # 24. DETECTER UNE BOUCLE SUR UN ETAT
    # --------------------------------------------------

    def has_self_loop(self, etat: Hashable) -> bool:
        """
        Vérifie si un état possède une transition vers lui-même.
        """
        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        return etat in self.transitions[etat].values()

    # --------------------------------------------------
    # 25. SYMBOLES CREANT UNE BOUCLE SUR UN ETAT
    # --------------------------------------------------

    def self_loop_symbols(self, etat: Hashable) -> FrozenSet[Hashable]:
        """
        Renvoie les symboles qui conduisent un état vers lui-même.
        """
        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        return frozenset(
            symbole
            for symbole, destination in self.transitions[etat].items()
            if destination == etat
        )

    # --------------------------------------------------
    # 26. COMPTER LE NOMBRE TOTAL DE TRANSITIONS
    # --------------------------------------------------

    def transition_count(self) -> int:
        """
        Compte toutes les transitions de l'automate.

        Deux transitions ayant la même destination mais
        des symboles différents sont comptées séparément.
        """
        return sum(
            len(transitions)
            for transitions in self.transitions.values()
        )

    # --------------------------------------------------
    # 27. VERIFIER SI L'AUTOMATE EST COMPLET
    # --------------------------------------------------

    def is_complete(self) -> bool:
        """
        Vérifie que chaque état possède une transition
        pour chacun des symboles de l'alphabet.
        """
        for etat in self.states:
            for symbole in self.input_symbols:
                if symbole not in self.transitions[etat]:
                    return False

        return True

    # --------------------------------------------------
    # 28. TROUVER LES TRANSITIONS MANQUANTES
    # --------------------------------------------------

    def missing_transitions(self):
        """
        Renvoie un dictionnaire associant chaque état
        aux symboles pour lesquels aucune transition
        n'est définie.

        Les états complets sont également présents
        avec un ensemble vide.
        """
        resultat = {}

        for etat in self.states:
            manquantes = self.input_symbols - frozenset(
                self.transitions[etat].keys()
            )

            resultat[etat] = frozenset(manquantes)

        return resultat

 
    # --------------------------------------------------
    # 29. VERIFIER SI UNE TRANSITION EXISTE
    # --------------------------------------------------

    def has_transition(
        self,
        etat: Hashable,
        symbole: Hashable,
    ) -> bool:
        """
        Vérifie si une transition est définie pour un état
        et un symbole donnés.
        """
        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        if symbole not in self.input_symbols:
            raise ValueError(f"Symbole inconnu : {symbole!r}")

        return symbole in self.transitions[etat]

    # --------------------------------------------------
    # 30. OBTENIR LA DESTINATION D'UNE TRANSITION
    # --------------------------------------------------

    def transition_destination(
        self,
        etat: Hashable,
        symbole: Hashable,
    ) -> Optional[Hashable]:
        """
        Renvoie l'état destination d'une transition.

        Renvoie None si la transition n'est pas définie.
        """
        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        if symbole not in self.input_symbols:
            raise ValueError(f"Symbole inconnu : {symbole!r}")

        return self.transitions[etat].get(symbole)

    # --------------------------------------------------
    # 31. EXECUTER UN MOT SUR L'AUTOMATE
    # --------------------------------------------------

    def run_word(self, mot) -> Optional[Hashable]:
        """
        Exécute un mot depuis l'état initial.

        Renvoie l'état final atteint ou None si une
        transition nécessaire est absente.
        """
        courant = self.initial_state

        for symbole in mot:
            if symbole not in self.input_symbols:
                raise ValueError(f"Symbole inconnu : {symbole!r}")

            destination = self.transitions[courant].get(symbole)

            if destination is None:
                return None

            courant = destination

        return courant

    # --------------------------------------------------
    # 32. VERIFIER SI UN MOT EST ACCEPTE
    # --------------------------------------------------

    def accepts_word(self, mot) -> bool:
        """
        Vérifie si un mot conduit à un état final.
        """
        etat_final = self.run_word(mot)

        return (
            etat_final is not None
            and etat_final in self.final_states
        )

    # --------------------------------------------------
    # 33. RETRACER L'EXECUTION D'UN MOT
    # --------------------------------------------------

    def run_word_trace(self, mot) -> Optional[Tuple[Hashable, ...]]:
        """
        Renvoie le parcours complet des états visités.

        Le premier élément est l'état initial.
        Le dernier élément est l'état atteint après le mot.

        Renvoie None si une transition nécessaire est absente.
        """
        courant = self.initial_state
        parcours = [courant]

        for symbole in mot:
            if symbole not in self.input_symbols:
                raise ValueError(f"Symbole inconnu : {symbole!r}")

            destination = self.transitions[courant].get(symbole)

            if destination is None:
                return None

            courant = destination
            parcours.append(courant)

        return tuple(parcours)


    # ==================================================
    # METHODES 34 A 38 : ANALYSE DU LANGAGE RECONNU
    # ==================================================

    # --------------------------------------------------
    # 34. ETATS FINAUX ACCESSIBLES
    # --------------------------------------------------

    def reachable_final_states(self) -> FrozenSet[Hashable]:
        """
        Renvoie les états finaux accessibles depuis
        l'état initial.
        """
        accessibles = self.accessible_states()

        return frozenset(
            accessibles & self.final_states
        )

    # --------------------------------------------------
    # 35. ETATS NON FINAUX ACCESSIBLES
    # --------------------------------------------------

    def reachable_non_final_states(self) -> FrozenSet[Hashable]:
        """
        Renvoie les états non finaux accessibles depuis
        l'état initial.
        """
        accessibles = self.accessible_states()

        return frozenset(
            accessibles - self.final_states
        )

    # --------------------------------------------------
    # 36. TROUVER UN MOT ACCEPTE DEPUIS UN ETAT
    # --------------------------------------------------

    def accepted_word_from_state(
        self,
        etat: Hashable,
    ) -> Optional[str]:
        """
        Recherche un mot conduisant à un état final
        depuis l'état donné.

        Renvoie None si aucun état final n'est accessible.
        """
        if etat not in self.states:
            raise ValueError(f"Etat inconnu : {etat!r}")

        file = deque([(etat, "")])
        visites = {etat}

        while file:
            courant, mot = file.popleft()

            if courant in self.final_states:
                return mot

            for symbole, suivant in self.transitions[courant].items():
                if suivant not in visites:
                    visites.add(suivant)
                    nouveau_mot = mot + symbole
                    file.append((suivant, nouveau_mot))

        return None

    # --------------------------------------------------
    # 37. TROUVER LE PLUS COURT MOT ACCEPTE
    # --------------------------------------------------

    def shortest_accepted_word(self) -> Optional[str]:
        """
        Recherche le plus court mot accepté par l'automate.

        Renvoie None si le langage reconnu est vide.
        """
        return self.accepted_word_from_state(
            self.initial_state
        )

    # --------------------------------------------------
    # 38. VERIFIER SI LE LANGAGE EST VIDE
    # --------------------------------------------------

    def language_empty(self) -> bool:
        """
        Vérifie si aucun état final n'est accessible
        depuis l'état initial.
        """
        return not self.reachable_final_states()
   
  
    # ==================================================
    # METHODES 39 A 41 : TAILLE DU LANGAGE
    # ==================================================

    # --------------------------------------------------
    # 39. CALCULER LA TAILLE DU LANGAGE
    # --------------------------------------------------

    def language_size(self) -> int | float:
        """
        Calcule le nombre de mots acceptés.

        Renvoie :
        - 0 si aucun mot n'est accepté ;
        - un entier si le langage est fini ;
        - float("inf") si le langage est infini.

        Le langage est infini s'il existe un cycle
        accessible depuis l'état initial et permettant
        encore d'atteindre un état final.
        """

        utiles = (
            self.accessible_states()
            & self.coaccessible_states()
        )

        if not utiles:
            return 0

        # Construire le graphe limité aux états utiles.
        adjacence = {
            etat: [
                destination
                for destination in self.transitions[etat].values()
                if destination in utiles
            ]
            for etat in utiles
        }

        # Calculer le degré entrant de chaque état.
        degres_entrants = {
            etat: 0 for etat in utiles
        }

        for destinations in adjacence.values():
            for destination in destinations:
                degres_entrants[destination] += 1

        # Tri topologique de Kahn.
        file = deque(
            etat
            for etat in utiles
            if degres_entrants[etat] == 0
        )

        ordre = []

        while file:
            courant = file.popleft()
            ordre.append(courant)

            for destination in adjacence[courant]:
                degres_entrants[destination] -= 1

                if degres_entrants[destination] == 0:
                    file.append(destination)

        # Un cycle dans le graphe utile signifie
        # que le langage contient une infinité de mots.
        if len(ordre) != len(utiles):
            return float("inf")

        # Calcul dynamique du nombre de mots acceptés
        # à partir de chaque état utile.
        nombres = {}

        for etat in reversed(ordre):
            nombre = 1 if etat in self.final_states else 0

            for destination in adjacence[etat]:
                nombre += nombres[destination]

            nombres[etat] = nombre

        return nombres[self.initial_state]

    # --------------------------------------------------
    # 40. VERIFIER SI LE LANGAGE EST FINI
    # --------------------------------------------------

    def is_language_finite(self) -> bool:
        """
        Renvoie True si le langage reconnu est fini,
        False s'il est infini.
        """
        return self.language_size() != float("inf")

    # --------------------------------------------------
    # 41. COMPTER LES MOTS JUSQU'A UNE LONGUEUR DONNEE
    # --------------------------------------------------

    def count_accepted_words(self, max_length: int) -> int:
        """
        Compte les mots acceptés dont la longueur
        est inférieure ou égale à max_length.

        La longueur du mot vide est 0.
        """

        if isinstance(max_length, bool) or not isinstance(max_length, int):
            raise TypeError("max_length doit être un entier.")

        if max_length < 0:
            raise ValueError("max_length doit être positif ou nul.")

        # Nombre de chemins de longueur 0 :
        # un seul chemin, depuis l'état initial.
        courants = {
            self.initial_state: 1
        }

        total = 0

        for longueur in range(max_length + 1):

            # Compter les mots acceptés de cette longueur.
            for etat, nombre in courants.items():
                if etat in self.final_states:
                    total += nombre

            # Construire les chemins de longueur suivante.
            suivants = {}

            for etat, nombre in courants.items():
                for destination in self.transitions[etat].values():
                    suivants[destination] = (
                        suivants.get(destination, 0) + nombre
                    )

            courants = suivants

        return total


