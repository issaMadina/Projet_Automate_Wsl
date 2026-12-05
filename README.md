# Automata Extensions

**Bibliothèque Python d'extensions pour la manipulation et l'analyse des automates finis.**

## Présentation

Automata Extensions enrichit la bibliothèque [automata-lib](https://pypi.org/project/automata-lib/) avec des fonctionnalités consacrées aux automates finis, aux langages réguliers et à leurs propriétés algébriques.

Le projet est organisé autour de trois niveaux :

- Analyse et manipulation des automates finis.
- Opérations et conversions entre automates, expressions régulières et grammaires.
- Étude des propriétés algébriques des langages réguliers.

## Environnement technique

- Python 3.10 ou supérieur.
- automata-lib 9.2.0.
- pytest 8.0 ou supérieur pour les tests.

## Installation

Cloner le dépôt :

```bash
git clone git@github.com:issaMadina/Projet_Automate_Wsl.git
cd Projet_Automate_Wsl
```

Créer et activer un environnement virtuel :

```bash
python -m venv .venv
source .venv/bin/activate
```

Installer le projet et ses dépendances :

```bash
python -m pip install -e ".[dev]"
```

## Utilisation

### 1. Importer les classes principales

```python
from automata_extensions.fa import ExtendedDFA, ExtendedNFA
```

### 2. Créer un automate déterministe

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

### 3. Tester la reconnaissance de mots

```python
print(automate.accepts_input("aa"))  # True
print(automate.accepts_input("a"))   # False
```

Le mot `aa` est accepté et le mot `a` est refusé.

## Fonctionnalités

### Niveau 1 — Analyse et manipulation

- Parcours en largeur et en profondeur.
- États accessibles et co-accessibles.
- États utiles et émondage.
- Composantes fortement connexes.
- Détection de cycles.
- Recherche de chemins et de mots les plus courts.
- Analyse des transitions et des degrés.
- Étude de la finitude et de la taille du langage.

### Niveau 2 — Opérations et conversions

- Union, intersection et différence.
- Concaténation et étoile de Kleene.
- Quotients à gauche et à droite.
- Déterminisation et conversions entre automates.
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

Le projet comporte actuellement 171 tests automatisés.

Exécuter tous les tests :

```bash
python -m pytest -v
```

Afficher un résumé :

```bash
python -m pytest -q
```

## Organisation du projet

```text
Projet_Automate_Wsl/
├── automata_extensions/
│   ├── fa/
│   │   ├── mixins/
│   │   ├── dfa.py
│   │   ├── nfa.py
│   │   ├── regex_conversion.py
│   │   └── syntactic_monoid.py
│   └── grammar/
│       ├── arden.py
│       ├── derivation.py
│       ├── regular.py
│       └── systems.py
├── tests/
├── LICENSE
├── Mon_Projet_Automate.ipynb
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Dépendances

Les dépendances sont déclarées dans `pyproject.toml`.

- `automata-lib` : bibliothèque de base pour les automates.
- `pytest` : exécution des tests.

## Licence

Ce projet est distribué sous licence MIT. Voir le fichier `LICENSE`.

## Auteur

Projet universitaire individuel consacré à la théorie des automates et aux langages formels.