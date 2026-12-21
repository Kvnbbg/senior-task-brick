"""
Modèles de données étanches pour la gestion de tâches.
Architecture senior : types stricts, validation à la construction,
enums pour états finis, exceptions métier dédiées.
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional, List
from uuid import UUID, uuid4


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Status(str, Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class DomainError(Exception):
    """Exception de base pour les erreurs métier."""
    pass


class InvalidTaskError(DomainError):
    """Tâche invalide (titre vide, transition illégale, etc.)."""
    pass


@dataclass(frozen=True)
class TaskId:
    """Identifiant fort (branded via newtype pattern)."""
    value: UUID

    @classmethod
    def generate(cls) -> "TaskId":
        return cls(uuid4())

    def __str__(self) -> str:
        return str(self.value)


@dataclass(frozen=True)
class Task:
    """
    Entité Task immuable.
    Invariants :
    - title non vide
    - transitions de status autorisées uniquement
    """
    id: TaskId
    title: str
    priority: Priority
    status: Status = Status.TODO
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __post_init__(self) -> None:
        if not self.title or not self.title.strip():
            raise InvalidTaskError("Le titre de la tâche ne peut pas être vide.")
        object.__setattr__(self, "title", self.title.strip())

    def transition_to(self, new_status: Status) -> "Task":
        """Retourne une nouvelle Task avec le statut mis à jour (immutabilité)."""
        allowed = {
            Status.TODO: {Status.IN_PROGRESS},
            Status.IN_PROGRESS: {Status.DONE, Status.TODO},
            Status.DONE: set(),
        }
        if new_status not in allowed.get(self.status, set()):
            raise InvalidTaskError(
                f"Transition interdite : {self.status.value} → {new_status.value}"
            )
        return Task(
            id=self.id,
            title=self.title,
            priority=self.priority,
            status=new_status,
            created_at=self.created_at,
            updated_at=datetime.now(timezone.utc),
        )

    def change_priority(self, new_priority: Priority) -> "Task":
        if self.status == Status.DONE:
            raise InvalidTaskError("Impossible de modifier la priorité d'une tâche terminée.")
        return Task(
            id=self.id,
            title=self.title,
            priority=new_priority,
            status=self.status,
            created_at=self.created_at,
            updated_at=datetime.now(timezone.utc),
        )


def create_task(title: str, priority: Priority = Priority.MEDIUM) -> Task:
    """Factory typée."""
    return Task(id=TaskId.generate(), title=title, priority=priority)


def filter_by_status(tasks: List[Task], status: Status) -> List[Task]:
    return [t for t in tasks if t.status == status]


def filter_by_priority(tasks: List[Task], priority: Priority) -> List[Task]:
    return [t for t in tasks if t.priority == priority]
