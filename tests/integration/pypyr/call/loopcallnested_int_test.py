"""Nested calls inside loops. These pipelines are in ./tests/pipelines/."""
from pypyr import pipelinerunner


def test_pipeline_nested():
    """Nested call control-of-flow works."""
    out = pipelinerunner.run('tests/pipelines/call/nested')

    assert out == {'out': [
        'begin',
        'A',
        'B',
        'C',
        'D',
        'end D',
        'end C',
        'end B',
        'end A',
        'end.'
    ]}

# region for


def test_pipeline_nested_for():
    """Nested call control-of-flow works with for loop."""
    out = pipelinerunner.run('tests/pipelines/call/nestedfor')

    assert out['out'] == [
        'begin',
        'sg1.1',
        'sg2.a',
        'sg2.b',
        'sg2.c',
        'sg1.2',
        'sg2.a',
        'sg2.b',
        'sg2.c',
        'sg1.3',
        'sg2.a',
        'sg2.b',
        'sg2.c',
        'end'
    ]


def test_pipeline_nested_for_deep():
    """Deep nested call control-of-flow works with for loop."""
    out = pipelinerunner.run('tests/pipelines/call/nestedfordeep')

    expected = ['begin']
    for a in range(1, 4):
        expected.append(f'A.{a}')
        for b in ('a', 'b', 'c'):
            expected.append(f'B.{b}')
            for c in ('i', 'ii', 'iii'):
                expected.append(f'C.{c}')
                for d in ('x', 'xx', 'xxx'):
                    expected.extend((f'D.{d}', 'end D'))
                expected.append('end C')
            expected.append('end B')
        expected.append('end A')
    expected.append('end')

    assert out['out'] == expected


def test_pipeline_nested_for_groups_from_iterators():
    """Nested call control-of-flow works with groups set from iterators."""
    out = pipelinerunner.run(
        'tests/pipelines/call/nestedforgroupsfromiterator')

    assert out['out'] == [
        'begin',
        'sg1.1',
        'A: a',
        'B: b',
        'C: c',
        'end SG1',
        'sg1.2',
        'A: a',
        'B: b',
        'C: c',
        'end SG1',
        'sg1.3',
        'A: a',
        'B: b',
        'C: c',
        'end SG1',
        'end'
    ]


def test_pipeline_nested_for_formatted_groups():
    """Nested call control-of-flow works with groups set dynamically."""
    out = pipelinerunner.run('tests/pipelines/call/nestedforformatted')

    assert out['out'] == [
        'begin',
        'sg1.1',
        'sg2.a',
        'sg2.b',
        'sg2.c',
        'sg1.2',
        'gr2==end',
        'gr2==end',
        'gr2==end',
        'sg1.3',
        'gr2==end',
        'gr2==end',
        'gr2==end',
        'end'
    ]

# endregion for

# region while


def test_pipeline_nested_while():
    """Nested call control-of-flow works with while loop."""
    out = pipelinerunner.run('tests/pipelines/call/nestedwhile')

    assert out['out'] == [
        'begin',
        'sg1.1',
        'sg2.1',
        'sg2.2',
        'sg2.3',
        'sg1.2',
        'sg2.1',
        'sg2.2',
        'sg2.3',
        'sg1.3',
        'sg2.1',
        'sg2.2',
        'sg2.3',
        'end'
    ]


def test_pipeline_nested_while_swallow():
    """Nested call control-of-flow works with while loop swallowing errors."""
    out = pipelinerunner.run('tests/pipelines/call/nestedwhileswallow')

    assert out['out'] == [
        'begin',
        'sg1.1',
        'sg2.1',
        'sg2.2',
        'sg2.3',
        'sg1.2',
        'sg2.1',
        'sg2.2',
        'sg2.3',
        'sg1.3',
        'sg2.1',
        'sg2.2',
        'sg2.3',
        'end'
    ]


def test_pipeline_nested_while_for():
    """Nested call control-of-flow works with while loop AND foreach."""
    out = pipelinerunner.run('tests/pipelines/call/nestedwhilefor')

    expected = ['begin']
    for outer in range(1, 4):
        for item in ('a', 'b', 'c'):
            expected.append(f'sg1.{outer}.{item}')
            for inner in range(1, 5):
                for inner_item in ('i', 'ii', 'iii'):
                    expected.append(f'sg2.{outer}.{item}.{inner}.{inner_item}')
            expected.append('sg1 end')
    expected.append('end')

    assert out['out'] == expected


def test_pipeline_nested_while_for_retry():
    """Nested call control-of-flow works with while AND foreach AND retry."""
    out = pipelinerunner.run('tests/pipelines/call/nestedwhileforretry')

    expected = ['begin']
    for outer in range(1, 4):
        for item in ('a', 'b', 'c'):
            for inner in range(1, 3):
                for inner_item in ('i', 'ii', 'iii'):
                    for retry in range(1, 4):
                        expected.append(
                            f'sg2.{outer}.{item}.{inner}.{inner_item}.{retry}')
                    expected.append('sg2 end')
            expected.extend((f'sg1.{outer}.{item}.2.iii.3', 'sg1 end'))
    expected.extend(('root.3.c.1', 'end'))

    assert out['out'] == expected

# endregion while

# region retries


def test_pipeline_nested_retries():
    """Nested call control-of-flow works with retry loop."""
    out = pipelinerunner.run('tests/pipelines/call/nestedretries')

    assert out['out'] == [
        'begin',
        'sg1.1',
        'sg2.1',
        'sg1.2',
        'sg2.1',
        'sg1.3',
        'sg2.1',
        'no err on sg1.3 Retry counter because of nesting is 1',
        'outer retry counter = 3',
        'end'
    ]
# endregion retries
