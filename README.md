# Automata Extensions

**Bibliothèque Python d'extensions pour la manipulation et l'analyse des automates finis.**

## Présentation

Automata Extensions est un projet Python qui enrichit la bibliothèque [automata-lib](https://pypi.org/project/automata-lib/) avec des fonctionnalités supplémentaires consacrées aux automates finis, aux langages réguliers et à leurs propriétés algébriques.

Le projet repose sur une architecture orientée objet utilisant des classes spécialisées et des mixins.

Il est organisé autour de trois axes :

- Analyse et manipulation des automates finis.
- Opérations et conversions entre automates, expressions régulières et grammaires.
- Étude des propriétés algébriques des langages réguliers.

## Environnement technique

| Élément | Version |
|---|---|
| Python | 3.12.3 (environnement de développement) |
| automata-lib | 9.2.0 |
| pytest | 9.2.0 (tests) |

Python 3.10 ou supérieur est requis.

## Installation

Cloner le dépôt :

```bash
git clone URL_DU_DEPOT
cd Projet_Automate_Wsl
```

Créer un environnement virtuel :

```bash
python -m venv .venv
source .venv/bin/activate
```

Installer le projet et ses dépendances de développement :

```bash
python -m pip install -e ".[dev]"
```

## Utilisation

Importer les classes principales :

```python
from automata_extensions.fa import ExtendedDFA, ExtendedNFA
```

Exemple de création d'un automate déterministe :

```python
automate = ExtendedDFA(
    states={"q0", "q1"},
    input_symbols={"a"},
    transitions={
        "q0": {"a": "q1"},
        "q1": {"a": "q0"},
    },
    initial_state="q0",
    final_states={"q0"},
)
```

Tester la reconnaissance de mots :

```python
print(automate.accepts_input("aa"))
print(automate.accepts_input("a"))
```

Le premier mot est accepté et le second est refusé.

## Fonctionnalités

### Niveau 1 — Analyse et manipulation des automates

- Parcours en largeur et en profondeur.
- États accessibles et co-accessibles.
- États utiles et automate émondé.
- Composantes fortement connexes.
- Détection de cycles.
- Recherche de chemins et de mots les plus courts.
- Analyse des transitions et des degrés.
- Étude de la finitude et de la taille du langage.

### Niveau 2 — Opérations et conversions

- Union, intersection et différence.
- Concaténation et étoile de Kleene.
- Quotients à gauche et à droite.
- Conversion entre automates finis.
- Construction de Thompson.
- Dérivées de Brzozowski.
- Conversion entre automate et expression régulière.

### Niveau 3 — Théorie des langages réguliers

- Conversion entre automates et grammaires régulières.
- Arbres de dérivation.
- Lemme d'Arden.
- Systèmes d'équations rationnelles.
- Classes de Myhill-Nerode.
- Automates résiduels.
- Morphismes d'automates.
- Monoïde syntaxique.

## Tests

Le projet utilise pytest.

Exécuter tous les tests :

```bash
python -m pytest -v
```

Exécuter les tests avec un affichage condensé :

```bash
python -m pytest -q
```

Le jeu de tests actuel comporte 171 tests automatisés.

## Organisation du projet

```text
Projet_Automate_Wsl/
│
├── automata_extensions/
│   ├── __init__.py
│   │
│   ├── fa/
│   │   ├── __init__.py
│   │   ├── dfa.py
│   │   ├── nfa.py
│   │   ├── regex_conversion.py
│   │   ├── syntactic_monoid.py
│   │   │
│   │   └── mixins/
│   │       ├── analyse.py
│   │       ├── grammar.py
│   │       ├── morphisms.py
│   │       ├── myhill_nerode.py
│   │       ├── operations.py
│   │       ├── residual.py
│   │       └── syntactic_monoid.py
│   │
│   └── grammar/
│       ├── arden.py
│       ├── derivation.py
│       ├── regular.py
│       └── systems.py
│
├── tests/
├── pyproject.toml
├── README.md
└── Mon_Projet_Automate.ipynb
```

## Dépendances

Les dépendances principales sont déclarées dans `pyproject.toml`.

- automata-lib : bibliothèque de base pour les automates.
- pytest : exécution des tests.

## Licence

Ce projet est distribué sous licence MIT. Voir le fichier `LICENSE`.

## Auteur

Projet universitaire individuel consacré à la théorie des automates et aux langages formels.
