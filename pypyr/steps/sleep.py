"""Pause the current pipeline for a configurable number of seconds."""
import math
from time import sleep


def run_step(context):
    """Pause for context['sleep'] seconds, defaulting to five when omitted."""
    duration = context.get_formatted('sleep') if 'sleep' in context else 5
    message = "sleep must be a finite, non-negative number of seconds"
    if isinstance(duration, bool):
        raise ValueError(message)
    try:
        seconds = float(duration)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(message) from error
    if not math.isfinite(seconds) or seconds < 0:
        raise ValueError(message)
    sleep(seconds)
