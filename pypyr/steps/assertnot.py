"""Step that asserts something is false or unequal to something else."""
import logging

from pypyr.errors import KeyNotInContextError
from pypyr.utils.types import cast_to_bool

logger = logging.getLogger(__name__)


def run_step(context):
    """Raise AssertionError if assertNot is true or its operands are equal.

    Accepts the same forms as the assert step under the assertNot key:

        assertNot: '{flag}'

        assertNot:
            this: '{actual}'
            equals: '{unwanted}'
            msg: unexpected value

    Without equals, this uses pypyr's boolean conversion. With equals, it
    compares the formatted operands directly. The optional msg replaces the
    default error message.
    """
    logger.debug("started")
    assert context, f"context must have value for {__name__}"
    context.assert_key_exists('assertNot', __name__)

    value = context.get_formatted('assertNot')
    options = value if isinstance(value, dict) else {}
    this = options.get('this', value)

    if 'equals' in options:
        if 'this' not in options:
            raise KeyNotInContextError(
                "you have to set assertNot.this to use assertNot.equals.")
        equals = options['equals']
        failed = this == equals
    else:
        failed = cast_to_bool(this)

    if failed:
        if 'msg' in options:
            raise AssertionError(options['msg'])
        if 'equals' in options:
            # Report types, not the values of the formatted operands.
            raise AssertionError(
                "assertNot assertNot['this'] is of type "
                f"{type(this).__name__} and equals assertNot['equals'] "
                f"of type {type(equals).__name__}.")

        # Refer to the original expression rather than its substituted value.
        literal = context['assertNot']
        if isinstance(literal, dict):
            literal = literal.get('this', literal)
        raise AssertionError(f"assertNot {literal} evaluated to True.")

    logger.debug("done")
