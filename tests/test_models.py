"""Tests unitaires minimaux couvrant les invariants métier."""
import pytest
from datetime import datetime

from src.models import (
    Priority,
    Status,
    Task,
    TaskId,
    InvalidTaskError,
    create_task,
    filter_by_status,
    filter_by_priority,
)


def test_create_task_success():
    task = create_task("Écrire la PR senior", Priority.HIGH)
    assert task.title == "Écrire la PR senior"
    assert task.priority == Priority.HIGH
    assert task.status == Status.TODO
    assert isinstance(task.id.value, type(TaskId.generate().value))
    assert task.created_at <= task.updated_at


def test_create_task_empty_title_raises():
    with pytest.raises(InvalidTaskError, match="titre"):
        create_task("   ")


def test_transition_valid():
    task = create_task("Test transition")
    in_progress = task.transition_to(Status.IN_PROGRESS)
    assert in_progress.status == Status.IN_PROGRESS
    assert in_progress.id == task.id
    assert in_progress.updated_at >= task.updated_at

    done = in_progress.transition_to(Status.DONE)
    assert done.status == Status.DONE


def test_transition_invalid_raises():
    task = create_task("Test invalid")
    with pytest.raises(InvalidTaskError, match="Transition interdite"):
        task.transition_to(Status.DONE)


def test_cannot_change_priority_when_done():
    task = create_task("Done task").transition_to(Status.IN_PROGRESS).transition_to(Status.DONE)
    with pytest.raises(InvalidTaskError, match="terminée"):
        task.change_priority(Priority.LOW)


def test_filter_functions():
    t1 = create_task("A", Priority.LOW)
    t2 = create_task("B", Priority.HIGH).transition_to(Status.IN_PROGRESS)
    t3 = create_task("C", Priority.HIGH)

    assert len(filter_by_status([t1, t2, t3], Status.TODO)) == 2
    assert len(filter_by_priority([t1, t2, t3], Priority.HIGH)) == 2
    assert filter_by_status([t1, t2, t3], Status.DONE) == []
