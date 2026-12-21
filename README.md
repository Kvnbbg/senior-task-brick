# Senior Brick — Gestion de Tâches Typée

**Objectif** : Démontrer une architecture senior face au « vibe coding ».

## Brique fonctionnelle isolée

Modèles de données étanches pour une entité `Task` :

- Types forts (`TaskId` branded, Enums `Priority`/`Status`)
- Immutabilité (dataclass frozen + méthodes qui retournent de nouvelles instances)
- Invariants métier protégés (`InvalidTaskError`)
- Transitions d’état explicites et contrôlées
- Factories et filtres purs

### Stack

- Python 3.10+
- Dataclasses + Enum (stdlib)
- Pytest pour les tests

## Tests

```bash
cd senior-brick
python -m pytest
```

Résultat attendu : **6 passed**.

## Choix techniques

- Pas de dépendances externes pour le cœur métier (portabilité maximale).
- Validation à la construction + post_init.
- Immutabilité pour éviter les effets de bord.
- Exceptions métier dédiées plutôt que des valeurs de retour ambiguës.

## Structure

```
src/models.py          # Modèles + logique
tests/test_models.py   # Couverture des invariants
pytest.ini
```

---

*Commit et PR générés dans le cadre d’un exercice de rigueur architecturale (21/12/2026).*
