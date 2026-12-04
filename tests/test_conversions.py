
from automata_extensions.fa.nfa import ExtendedNFA
from automata_extensions.fa.dfa import ExtendedDFA


def test_thompson_accepte():
    automate = ExtendedNFA.from_regex(
        "(a|b)*abb",
        input_symbols={"a", "b"},
    )

    assert automate.accepts_input("abb")
    assert automate.accepts_input("aabb")
    assert automate.accepts_input("babb")


def test_thompson_refuse():
    automate = ExtendedNFA.from_regex(
        "(a|b)*abb",
        input_symbols={"a", "b"},
    )

    assert not automate.accepts_input("")
    assert not automate.accepts_input("ab")
    assert not automate.accepts_input("aab")


def test_determinisation_accepte():
    afn = ExtendedNFA.from_regex(
        "(a|b)*abb",
        input_symbols={"a", "b"},
    )

    afd = ExtendedDFA.from_nfa(afn)

    assert afd.accepts_input("abb")
    assert afd.accepts_input("aabb")
    assert afd.accepts_input("babb")


def test_determinisation_refuse():
    afn = ExtendedNFA.from_regex(
        "(a|b)*abb",
        input_symbols={"a", "b"},
    )

    afd = ExtendedDFA.from_nfa(afn)

    assert not afd.accepts_input("")
    assert not afd.accepts_input("ab")
    assert not afd.accepts_input("aab")


def test_determinisation_conserve_alphabet():
    afn = ExtendedNFA.from_regex(
        "(a|b)*abb",
        input_symbols={"a", "b"},
    )

    afd = ExtendedDFA.from_nfa(afn)

    assert afd.input_symbols == {"a", "b"}
