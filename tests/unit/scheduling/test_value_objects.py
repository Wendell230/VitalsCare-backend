"""Unit tests for scheduling value objects — no database required."""

import pytest
from datetime import datetime, timezone

from shared.domain.exceptions import ValidationException
from modules.scheduling.domain.value_objects import AvailabilityWindow, TimeSlot


pytestmark = pytest.mark.unit


class TestTimeSlot:
    def test_valid_slot_created(self) -> None:
        slot = TimeSlot(
            start=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
        )
        assert slot.duration_minutes() == 60

    def test_start_after_end_raises(self) -> None:
        with pytest.raises(ValidationException):
            TimeSlot(
                start=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
                end=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
            )

    def test_start_equal_end_raises(self) -> None:
        t = datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc)
        with pytest.raises(ValidationException):
            TimeSlot(start=t, end=t)

    def test_overlapping_slots(self) -> None:
        a = TimeSlot(
            start=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
        )
        b = TimeSlot(
            start=datetime(2026, 6, 22, 9, 30, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 10, 30, tzinfo=timezone.utc),
        )
        assert a.overlaps(b)
        assert b.overlaps(a)

    def test_adjacent_slots_do_not_overlap(self) -> None:
        a = TimeSlot(
            start=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
        )
        b = TimeSlot(
            start=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 11, 0, tzinfo=timezone.utc),
        )
        assert not a.overlaps(b)

    def test_non_overlapping_slots(self) -> None:
        a = TimeSlot(
            start=datetime(2026, 6, 22, 8, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
        )
        b = TimeSlot(
            start=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 11, 0, tzinfo=timezone.utc),
        )
        assert not a.overlaps(b)

    def test_slot_contained_inside_another_overlaps(self) -> None:
        outer = TimeSlot(
            start=datetime(2026, 6, 22, 8, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 12, 0, tzinfo=timezone.utc),
        )
        inner = TimeSlot(
            start=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
        )
        assert outer.overlaps(inner)


class TestAvailabilityWindow:
    def test_contains_slot_on_correct_weekday(self) -> None:
        window = AvailabilityWindow(
            weekday=0, start_hour=8, start_minute=0, end_hour=18, end_minute=0
        )
        slot = TimeSlot(
            start=datetime(2026, 6, 22, 9, 0, tzinfo=timezone.utc),  # Monday
            end=datetime(2026, 6, 22, 10, 0, tzinfo=timezone.utc),
        )
        assert window.contains_slot(slot)

    def test_does_not_contain_slot_on_wrong_weekday(self) -> None:
        window = AvailabilityWindow(
            weekday=0, start_hour=8, start_minute=0, end_hour=18, end_minute=0
        )
        slot = TimeSlot(
            start=datetime(2026, 6, 23, 9, 0, tzinfo=timezone.utc),  # Tuesday
            end=datetime(2026, 6, 23, 10, 0, tzinfo=timezone.utc),
        )
        assert not window.contains_slot(slot)

    def test_slot_outside_window_hours(self) -> None:
        window = AvailabilityWindow(
            weekday=0, start_hour=8, start_minute=0, end_hour=12, end_minute=0
        )
        slot = TimeSlot(
            start=datetime(2026, 6, 22, 13, 0, tzinfo=timezone.utc),
            end=datetime(2026, 6, 22, 14, 0, tzinfo=timezone.utc),
        )
        assert not window.contains_slot(slot)

    def test_invalid_weekday_raises(self) -> None:
        with pytest.raises(ValidationException):
            AvailabilityWindow(
                weekday=7, start_hour=8, start_minute=0, end_hour=18, end_minute=0
            )

    def test_invalid_window_time_raises(self) -> None:
        with pytest.raises(ValidationException):
            AvailabilityWindow(
                weekday=0, start_hour=18, start_minute=0, end_hour=8, end_minute=0
            )
