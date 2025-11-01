import json
import tempfile
import os

import pytest

import backend as app_mod


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a temporary sqlite db so tests don't touch the repo db file
    temp_db = str(tmp_path / "test.db")
    # Point the package to the temp DB and initialize it
    monkeypatch.setattr(app_mod, 'DATABASE_FILE', temp_db)
    app_mod.init_db(temp_db)
    with app_mod.app.test_client() as client:
        yield client


def test_register_and_check_user(client):
    # Register a new user
    res = client.post('/register', json={'username': 'alice'})
    assert res.status_code == 200
    data = res.get_json()
    assert data.get('message') == 'Registered'

    # Check user now exists
    res = client.post('/check-user', json={'username': 'alice'})
    assert res.status_code == 200
    data = res.get_json()
    assert data.get('exists') is True
    assert isinstance(data.get('high_score'), int)


def test_update_score_higher_updates(client):
    # create user
    client.post('/register', json={'username': 'bob'})
    # update score
    res = client.post('/update-score', json={'username': 'bob', 'score': 5})
    assert res.status_code == 200
    # check high score
    res = client.post('/check-user', json={'username': 'bob'})
    data = res.get_json()
    assert data.get('high_score') == 5


def test_update_score_not_integer(client):
    client.post('/register', json={'username': 'carol'})
    res = client.post('/update-score', json={'username': 'carol', 'score': 'not-an-int'})
    assert res.status_code == 400
    data = res.get_json()
    assert 'error' in data


def test_update_score_user_not_found(client):
    res = client.post('/update-score', json={'username': 'doesnotexist', 'score': 3})
    assert res.status_code == 404
    data = res.get_json()
    assert data.get('message') == 'User not found'
