import numpy as np
import pymupdf
import pytest

from src.services.study import extract_chunks, parse_items, search


def test_chunks_keep_page_numbers():
    doc = pymupdf.open()
    doc.new_page().insert_text((50, 50), "first page")
    doc.new_page().insert_text((50, 50), "second page")
    assert extract_chunks(doc.tobytes()) == (2, [(1, "first page"), (2, "second page")])


def test_rejects_non_pdf():
    with pytest.raises(ValueError):
        extract_chunks(b"hello")


def test_search_returns_closest_first():
    rows = [{"embedding": np.array(v, dtype="float32").tobytes()} for v in ([1, 0], [0, 1])]
    assert search(rows, np.array([[0, 1]], dtype="float32"))[0] is rows[1]


def test_parse_items_validates_quiz():
    good = '[{"question": "q", "options": ["a","b","c","d"], "answer": "a"}]'
    assert parse_items(good, "quiz")[0]["answer"] == "a"
    for bad in ("nope", "[]", good.replace('"answer": "a"', '"answer": "z"')):
        with pytest.raises(ValueError):
            parse_items(bad, "quiz")
