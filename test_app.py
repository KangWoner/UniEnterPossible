
import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_index(client):
    """Test the index page."""
    rv = client.get('/')
    assert rv.status_code == 200

def test_load_data_failure(client):
    """Test loading data with a bad URL."""
    rv = client.post('/load_data', json={'csv_url': 'bad_url'})
    json_data = rv.get_json()
    assert rv.status_code == 500
    assert json_data['success'] is False

def test_ask_ai_no_data(client):
    """Test asking a question before loading data."""
    rv = client.post('/ask', json={'question': 'What is the meaning of life?'})
    json_data = rv.get_json()
    assert json_data['answer'] == 'Please load data before asking a question.'
