"""Testy maszyny stanów przejazdu i dozwolonych przejść."""
import pytest

from app.core.trip_state_machine import can_transition, allowed_next_states, TRIP_TRANSITIONS
from app.utils.enums import TripStatus


def test_planned_to_loading():
    assert can_transition(TripStatus.PLANNED, TripStatus.LOADING) is True
    assert can_transition(TripStatus.PLANNED, TripStatus.IN_TRANSIT) is False


def test_loading_to_in_transit():
    assert can_transition(TripStatus.LOADING, TripStatus.IN_TRANSIT) is True
    assert can_transition(TripStatus.LOADING, TripStatus.COMPLETED) is False


def test_in_transit_to_unloading():
    assert can_transition(TripStatus.IN_TRANSIT, TripStatus.UNLOADING) is True


def test_unloading_to_completed():
    assert can_transition(TripStatus.UNLOADING, TripStatus.COMPLETED) is True


def test_completed_has_no_transitions():
    assert allowed_next_states(TripStatus.COMPLETED) == []
    assert can_transition(TripStatus.COMPLETED, TripStatus.PLANNED) is False


def test_cancelled_from_planned():
    assert can_transition(TripStatus.PLANNED, TripStatus.CANCELLED) is True


def test_allowed_next_states():
    assert set(allowed_next_states(TripStatus.PLANNED)) == {
        TripStatus.LOADING,
        TripStatus.CANCELLED,
    }
