from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shared.domain.events import DomainEvent


@dataclass
class Entity:
    """
    Base for all domain entities.
    Collects domain events that are dispatched after persistence (Outbox pattern stub).
    """

    id: uuid.UUID = field(default_factory=uuid.uuid4)
    _events: list["DomainEvent"] = field(default_factory=list, init=False, repr=False)

    def record_event(self, event: "DomainEvent") -> None:
        self._events.append(event)

    def pull_events(self) -> list["DomainEvent"]:
        """Drains and returns accumulated domain events."""
        events, self._events = self._events, []
        return events

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Entity):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
