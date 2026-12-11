from backend import db_helper
def test_fetch_for_date_invalid():
    expense = db_helper.fetch_expense_date('2026-06-3')

    assert len(expense) == 0

def fetch_invalid_range():
    summary = db_helper.fetch_expense_summary('9999-05-5','9999-05-8')
    assert len (summary) == 0
def test_fetch_for_date():
    expense = db_helper.fetch_expense_date('2026-10-08')
    assert len(expense) == 1
    assert expense[0]['expense_date'].isoformat() == '2026-10-08'
    assert expense[0]['amount'] == 6000
    assert expense[0]['category'] == 'shopping'
    assert expense[0]['note'] == 'cloths and grocary'