"""Tests for the assertnot pipeline step."""
import importlib

import pytest

from pypyr.context import Context
from pypyr.errors import KeyNotInContextError
from pypyr.pipelinerunner import run


@pytest.fixture
def assert_not():
    """Load the step through its public module name."""
    return importlib.import_module('pypyr.steps.assertnot').run_step


@pytest.mark.parametrize('value', [
    False, None, 0, [], {}, 'False', 'an arbitrary string',
    {'this': '{flag}'}, {'this': '1', 'equals': 1},
])
def test_assertnot_passes(assert_not, value):
    """False assertions and unequal operands pass without changing context."""
    context = Context({'assertNot': value, 'flag': False})
    assert assert_not(context) is None
    assert context == {'assertNot': value, 'flag': False}


@pytest.mark.parametrize('value,literal', [
    ('{flag}', '{flag}'), ({'this': '{flag}'}, '{flag}'),
    ('1.0', '1.0'), ({'other': 1}, "{'other': 1}"),
])
def test_assertnot_rejects_true(assert_not, value, literal):
    """Use the original expression, not a substituted value, on failure."""
    with pytest.raises(AssertionError) as exc:
        assert_not(Context({'assertNot': value, 'flag': True}))
    assert str(exc.value) == f'assertNot {literal} evaluated to True.'


def test_assertnot_equal(assert_not):
    """Detect equal objects after substitution without showing their values."""
    with pytest.raises(AssertionError) as exc:
        assert_not(Context({'assertNot': {'this': '{a}', 'equals': '{b}'},
                            'a': ['private'], 'b': ['private']}))
    assert str(exc.value) == ("assertNot assertNot['this'] is of type list "
                              "and equals assertNot['equals'] of type list.")


def test_assertnot_custom_message(assert_not):
    """An explicit null operand is present and msg supports substitution."""
    with pytest.raises(AssertionError) as exc:
        assert_not(Context({'assertNot': {'this': None, 'equals': None,
                                          'msg': 'unexpected {name}'},
                            'name': 'match'}))
    assert str(exc.value) == 'unexpected match'


@pytest.mark.parametrize('msg', ['custom message', None])
def test_assertnot_boolean_custom_message_skips_default(assert_not, msg):
    """Use the explicit message without formatting the original operand."""

    class Unformattable:
        """An operand that can be tested for truth but not displayed."""

        def __init__(self, value):
            """Set the boolean value."""
            self.value = value

        def __bool__(self):
            """Return the operand's truth value."""
            return self.value

        def __format__(self, format_spec):
            """Reject attempts to interpolate the operand."""
            raise ValueError('operand must not be formatted')

    assert_step = importlib.import_module('pypyr.steps.assert')
    with pytest.raises(AssertionError) as positive:
        assert_step.run_step(Context({'assert': {'this': Unformattable(False),
                                                 'msg': msg}}))
    assert positive.value.args == (msg,)

    with pytest.raises(AssertionError) as negative:
        assert_not(Context({'assertNot': {'this': Unformattable(True),
                                          'msg': msg}}))
    assert negative.value.args == positive.value.args


def test_assertnot_invalid_input(assert_not):
    """Missing inputs are errors, not successful negative assertions."""
    with pytest.raises(KeyNotInContextError, match='assertNot'):
        assert_not(Context({'assert': False}))
    with pytest.raises(KeyNotInContextError, match='assertNot.this'):
        assert_not(Context({'assertNot': {'equals': None}}))


def test_assertnot_pipeline():
    """Resolve both assertion steps by name in a YAML pipeline."""
    pipeline = """\
steps:
  - name: pypyr.steps.assert
    in:
      assert: '{enabled}'
  - name: pypyr.steps.assertnot
    in:
      assertNot:
        this: '{actual}'
        equals: '{forbidden}'
        msg: forbidden result
"""
    args = dict(enabled=True, actual='a', forbidden='b')
    run(pipeline, dict_in=args, loader='pypyr.loaders.string')
    with pytest.raises(AssertionError, match='^forbidden result$'):
        run(pipeline, dict_in={**args, 'forbidden': 'a'},
            loader='pypyr.loaders.string')
