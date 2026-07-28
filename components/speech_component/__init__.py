import os

import streamlit.components.v1 as components

_component_func = components.declare_component(
    "speech_component",
    path=os.path.join(os.path.dirname(__file__), "frontend"),
)


def speech_turn(question: str, key=None):
    """Speak `question` aloud in the browser and return the candidate's transcribed
    spoken answer once they finish recording, or None while waiting."""
    return _component_func(question=question, key=key, default=None)
