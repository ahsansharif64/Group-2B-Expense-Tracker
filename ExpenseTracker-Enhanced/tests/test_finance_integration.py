from datetime import date
from expense_tracker.db import get_db

def test_finance_page_and_budget(client):
    assert client.get('/finance/').status_code == 200
    with client.session_transaction() as sess:
        token = sess['finance_csrf']
    month = date.today().isoformat()[:7]
    response = client.post('/finance/', data={'csrf': token,'action':'budget','category':'Food','month':month,'amount':'100'}, follow_redirects=True)
    assert response.status_code == 200
    assert b'Within budget' in response.data

def test_recurring_visible_in_original_database(app, client):
    client.get('/finance/')
    with client.session_transaction() as sess:
        token = sess['finance_csrf']
    today = date.today().isoformat()
    client.post('/finance/', data={'csrf':token,'action':'rule','category':'Bills','description':'Internet','amount':'25','start':today})
    for _ in range(2):
        assert client.post('/finance/', data={'csrf':token,'action':'generate'}).status_code == 302
    with app.app_context():
        assert get_db().execute("SELECT COUNT(*) FROM expenses WHERE description='Internet'").fetchone()[0] == 1

def test_missing_csrf(client):
    assert client.post('/finance/', data={'action':'generate'}).status_code == 400
