from datetime import date
from extract import extract_tasks

def run(text):
    return extract_tasks([{"start": 0, "text": text}], date(2026, 12, 26))  # a Saturday

def test_request_with_owner_and_day():
    t = run("Riya, can you send the poster design by Friday?")[0]
    assert (t["owner"], t["due"]) == ("Riya", "2027-01-01")

def test_statement_with_tomorrow():
    t = run("Aman will book the hall tomorrow.")[0]
    assert (t["owner"], t["due"]) == ("Aman", "2026-12-27")

def test_vague_suggestion_is_skipped():
    assert run("We should do something fun sometime.") == []
