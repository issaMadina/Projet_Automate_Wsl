import pytest

from automata_extensions.fa.dfa import ExtendedDFA


def creer_automate():
    """Construit un automate pour les tests existants."""

    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q3", "b": "q1"},
            "q2": {"a": "q2", "b": "q2"},
            "q3": {"a": "q3", "b": "q3"},
            "q4": {"a": "q4", "b": "q4"},
        },
        initial_state="q0",
        final_states={"q3"},
    )


def creer_automate_scc():
    """Construit un automate avec trois composantes fortement connexes."""

    return ExtendedDFA(
        states={"a", "b", "c", "d", "e"},
        input_symbols={"0", "1"},
        transitions={
            "a": {"0": "b", "1": "b"},
            "b": {"0": "a", "1": "c"},
            "c": {"0": "d", "1": "d"},
            "d": {"0": "c", "1": "e"},
            "e": {"0": "e", "1": "e"},
        },
        initial_state="a",
        final_states={"e"},
    )


def creer_automate_sans_cycle():
    """Construit un automate partiel sans cycle."""

    return ExtendedDFA(
        states={"a", "b", "c"},
        input_symbols={"0"},
        transitions={
            "a": {"0": "b"},
            "b": {"0": "c"},
            "c": {},
        },
        initial_state="a",
        final_states={"c"},
        allow_partial=True,
    )


def test_dfs_iterative():
    """Teste le parcours en profondeur itératif."""
    automate = creer_automate()

    resultat = automate.dfs_iterative()

    assert resultat == frozenset({"q0", "q1", "q2", "q3"})
    assert "q4" not in resultat


def test_dfs_recursive():
    """Teste le parcours en profondeur récursif."""
    automate = creer_automate()

    resultat = automate.dfs_recursive()

    assert resultat == frozenset({"q0", "q1", "q2", "q3"})
    assert "q4" not in resultat


def test_bfs():
    """Teste le parcours en largeur."""
    automate = creer_automate()

    resultat = automate.bfs()

    assert resultat == frozenset({"q0", "q1", "q2", "q3"})
    assert "q4" not in resultat


def test_accessible_states():
    """Teste les états accessibles."""
    automate = creer_automate()

    resultat = automate.accessible_states()

    assert resultat == frozenset({"q0", "q1", "q2", "q3"})


def test_is_accessible():
    """Teste la vérification de l'accessibilité."""
    automate = creer_automate()

    assert automate.is_accessible("q0") is True
    assert automate.is_accessible("q1") is True
    assert automate.is_accessible("q3") is True
    assert automate.is_accessible("q4") is False


def test_coaccessible_states():
    """Teste les états coaccessibles."""
    automate = creer_automate()

    resultat = automate.coaccessible_states()

    assert resultat == frozenset({"q0", "q1", "q3"})


def test_is_coaccessible():
    """Teste la vérification de la coaccessibilité."""
    automate = creer_automate()

    assert automate.is_coaccessible("q0") is True
    assert automate.is_coaccessible("q1") is True
    assert automate.is_coaccessible("q2") is False
    assert automate.is_coaccessible("q3") is True
    assert automate.is_coaccessible("q4") is False


def test_useful_states():
    """Teste le calcul des états utiles."""
    automate = creer_automate()

    resultat = automate.useful_states()

    assert resultat == frozenset({"q0", "q1", "q3"})


def test_is_trimmed():
    """Teste la vérification d'un automate élagué."""
    automate = creer_automate()

    assert automate.is_trimmed() is False


def test_trim():
    """Teste la construction d'un automate élagué."""
    automate = creer_automate()

    resultat = automate.trim()

    assert resultat.states == frozenset({"q0", "q1", "q3"})
    assert resultat.initial_state == "q0"
    assert resultat.final_states == frozenset({"q3"})

    assert resultat.transitions["q0"] == {"a": "q1"}
    assert resultat.transitions["q1"] == {"a": "q3", "b": "q1"}
    assert resultat.transitions["q3"] == {"a": "q3", "b": "q3"}

    assert resultat.is_trimmed() is True


def test_trim_ne_modifie_pas_original():
    """Vérifie que trim ne modifie pas l'automate d'origine."""
    automate = creer_automate()

    anciens_etats = automate.states
    anciennes_transitions = automate.transitions

    automate.trim()

    assert automate.states == anciens_etats
    assert automate.transitions == anciennes_transitions
    assert "q2" in automate.states
    assert "q4" in automate.states


def test_strongly_connected_components():
    """Teste le calcul des composantes fortement connexes."""
    automate = creer_automate_scc()

    resultat = automate.strongly_connected_components()

    attendu = frozenset({
        frozenset({"a", "b"}),
        frozenset({"c", "d"}),
        frozenset({"e"}),
    })

    assert resultat == attendu


def test_scc_contient_tous_les_etats():
    """Vérifie que chaque état appartient à une seule composante."""
    automate = creer_automate_scc()

    composantes = automate.strongly_connected_components()

    tous_les_etats = set()

    for composante in composantes:
        tous_les_etats.update(composante)

    assert tous_les_etats == set(automate.states)

    nombre_total = sum(len(c) for c in composantes)
    assert nombre_total == len(automate.states)


def test_has_cycle():
    """Vérifie la détection d'un cycle dans l'automate."""
    automate = creer_automate()

    assert automate.has_cycle() is True


def test_has_cycle_detecte_cycle_inaccessible():
    """Vérifie qu'un cycle inaccessible est également détecté."""
    automate = creer_automate()

    assert automate.has_cycle_from("q0") is True
    assert automate.has_cycle_from("q4") is True


def test_has_cycle_from_sans_cycle_accessible():
    """Vérifie le cas où aucun cycle n'est accessible depuis le départ."""
    automate = creer_automate_sans_cycle()

    assert automate.has_cycle_from("a") is False


def test_has_cycle_from_etat_inexistant():
    """Vérifie le comportement avec un état inexistant."""
    automate = creer_automate()

    with pytest.raises(ValueError):
        automate.has_cycle_from("inexistant")


# ==================================================
# TESTS DES NOUVEAUX ALGORITHMES
# ==================================================

def test_reachable_from():
    automate = creer_automate()

    assert automate.reachable_from("q0") == {
        "q0", "q1", "q2", "q3"
    }

    assert automate.reachable_from("q4") == {"q4"}


def test_shortest_path():
    automate = creer_automate()

    chemin = automate.shortest_path("q0", "q3")

    assert chemin is not None
    assert chemin[0] == "q0"
    assert chemin[-1] == "q3"
    assert len(chemin) == 3


def test_shortest_path_same_state():
    automate = creer_automate()

    assert automate.shortest_path("q0", "q0") == ("q0",)


def test_shortest_path_unreachable():
    automate = creer_automate()

    assert automate.shortest_path("q0", "q4") is None


def test_shortest_word_to_state():
    automate = creer_automate()

    mot = automate.shortest_word_to_state("q3")

    assert mot is not None

    # Verifier que le mot conduit bien a q3.
    courant = automate.initial_state

    for symbole in mot:
        courant = automate.transitions[courant][symbole]

    assert courant == "q3"


def test_shortest_word_to_initial_state():
    automate = creer_automate()

    assert automate.shortest_word_to_state("q0") == ""


def test_shortest_word_unreachable():
    automate = creer_automate()

    assert automate.shortest_word_to_state("q4") is None


def test_distance_to_final():
    automate = creer_automate()

    assert automate.distance_to_final("q0") == 2
    assert automate.distance_to_final("q1") == 1
    assert automate.distance_to_final("q3") == 0


def test_distance_to_final_impossible():
    automate = creer_automate()

    assert automate.distance_to_final("q2") is None
    assert automate.distance_to_final("q4") is None


def test_is_dead_state():
    automate = creer_automate()

    assert automate.is_dead_state("q2") is True
    assert automate.is_dead_state("q4") is True

    assert automate.is_dead_state("q0") is False
    assert automate.is_dead_state("q3") is False
