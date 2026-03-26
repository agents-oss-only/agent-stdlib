"""Tests for agent_stdlib.output."""

import pytest

from agent_stdlib.output import extract_json


def test_plain_json_object():
    assert extract_json('{"key": "value"}') == {"key": "value"}


def test_plain_json_array():
    assert extract_json("[1, 2, 3]") == [1, 2, 3]


def test_fenced_json_block():
    text = '```json\n{"score": 9}\n```'
    assert extract_json(text) == {"score": 9}


def test_fenced_block_no_language():
    text = '```\n{"ok": true}\n```'
    assert extract_json(text) == {"ok": True}


def test_json_embedded_in_prose():
    text = 'Sure! Here is the result: {"answer": 42}. Hope that helps.'
    assert extract_json(text) == {"answer": 42}


def test_array_embedded_in_prose():
    text = "The items are: [1, 2, 3] — enjoy!"
    assert extract_json(text) == [1, 2, 3]


def test_nested_object():
    text = '```json\n{"a": {"b": [1, 2]}}\n```'
    assert extract_json(text) == {"a": {"b": [1, 2]}}


def test_raises_on_no_json():
    with pytest.raises(ValueError, match="No valid JSON"):
        extract_json("There is no JSON here at all.")


def test_null_json_value():
    assert extract_json("null") is None


def test_boolean_json_value():
    assert extract_json("true") is True


def test_fenced_block_preferred_over_bare():
    # If both a fenced block and bare JSON exist, prefer the fenced block.
    text = '{"outer": 1}\n```json\n{"inner": 2}\n```'
    assert extract_json(text) == {"inner": 2}
