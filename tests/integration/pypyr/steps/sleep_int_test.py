"""Run the sleep step from a YAML pipeline."""
from textwrap import dedent
from unittest.mock import patch

from pypyr import pipelinerunner


def test_sleep_pipeline_step():
    """Run the registered step with an interpolated delay."""
    pipeline = dedent("""\
        steps:
          - name: pypyr.steps.set
            in:
              set:
                pause: 0.25
          - name: pypyr.steps.sleep
            in:
              sleep: '{pause}'
        """)
    with patch('pypyr.steps.sleep.sleep') as sleep:
        pipelinerunner.run(
            pipeline_name=pipeline, loader='pypyr.loaders.string'
        )
        sleep.assert_called_once_with(0.25)
