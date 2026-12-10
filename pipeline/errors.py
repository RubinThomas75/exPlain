"""Errors an agent can correct by changing a tool argument."""


class PipelineError(Exception):
    """A refused tool call, with a message that says what to fix."""
