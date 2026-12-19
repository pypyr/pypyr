"""Tests for the pipeline sleep step."""
from unittest.mock import patch

import pytest

from pypyr.context import Context
from pypyr.steps.sleep import run_step


@pytest.mark.parametrize(('values', 'seconds'), [
    ({}, 5),
    ({'sleep': 0}, 0),
    ({'sleep': 1.25}, 1.25),
    ({'sleep': '{delay}', 'delay': '2.75'}, 2.75),
])
def test_sleep_duration(values, seconds):
    """Use the default, explicit numbers, or a substituted decimal."""
    with patch('pypyr.steps.sleep.sleep') as sleep:
        run_step(Context(values))
        sleep.assert_called_once_with(seconds)


@pytest.mark.parametrize('duration', [
    -1, float('inf'), float('nan'), None, True, 'not a number', 10**400,
])
def test_sleep_rejects_invalid_duration(duration):
    """Reject invalid durations without pausing the pipeline."""
    with patch('pypyr.steps.sleep.sleep') as sleep:
        with pytest.raises(ValueError, match='finite, non-negative'):
            run_step(Context({'sleep': duration}))
        sleep.assert_not_called()
