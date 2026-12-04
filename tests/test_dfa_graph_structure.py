
import pytest

from automata_extensions.fa.dfa import ExtendedDFA


@pytest.fixture
def automate():
    return ExtendedDFA(
        states={"q0", "q1", "q2", "q3", "q4"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q3"},
            "q2": {"a": "q3"},
            "q3": {"b": "q3"},
            "q4": {},
        },
        initial_state="q0",
        final_states={"q3"},
        allow_partial=True,
    )


# TEST 19 : SUCCESSORS

def test_successors(automate):
    assert automate.successors("q0") == {"q1", "q2"}
    assert automate.successors("q3") == {"q3"}
    assert automate.successors("q4") == set()


def test_successors_etat_inexistant(automate):
    with pytest.raises(ValueError):
        automate.successors("q5")


# TEST 20 : PREDECESSORS

def test_predecessors(automate):
    assert automate.predecessors("q3") == {
        "q1", "q2", "q3"
    }

    assert automate.predecessors("q0") == set()
    assert automate.predecessors("q1") == {"q0"}


def test_predecessors_etat_inexistant(automate):
    with pytest.raises(ValueError):
        automate.predecessors("q5")


# TEST 21 : OUT DEGREE

def test_out_degree(automate):
    assert automate.out_degree("q0") == 2
    assert automate.out_degree("q1") == 1
    assert automate.out_degree("q3") == 1
    assert automate.out_degree("q4") == 0


def test_out_degree_etat_inexistant(automate):
    with pytest.raises(ValueError):
        automate.out_degree("q5")


# TEST 22 : IN DEGREE

def test_in_degree(automate):
    assert automate.in_degree("q0") == 0
    assert automate.in_degree("q1") == 1
    assert automate.in_degree("q2") == 1
    assert automate.in_degree("q3") == 3
    assert automate.in_degree("q4") == 0


def test_in_degree_etat_inexistant(automate):
    with pytest.raises(ValueError):
        automate.in_degree("q5")


# TEST 23 : DEGREE TOTAL

def test_degree(automate):
    assert automate.degree("q0") == 2
    assert automate.degree("q1") == 2
    assert automate.degree("q2") == 2
    assert automate.degree("q3") == 4
    assert automate.degree("q4") == 0


def test_degree_etat_inexistant(automate):
    with pytest.raises(ValueError):
        automate.degree("q5")

