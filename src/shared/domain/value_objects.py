from dataclasses import dataclass


@dataclass(frozen=True)
class ValueObject:
    """
    Marker base for value objects.
    Equality is structural (all fields), enforced by frozen dataclass.
    """
