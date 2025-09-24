import pytest
from fastapi.testclient import TestClient
from app.main import app
from app import database

client = TestClient(app)

def setup_module(module):
    # recreate DB fresh for tests
    database.init_db()

def test_create_get_retire_flow():
    payload = {
        'project_name': 'Test Project',
        'registry': 'TEST',
        'vintage': '2025',
        'quantity': 5
    }
    r = client.post('/records', json=payload)
    assert r.status_code in (200,201)
    body = r.json()
    assert 'id' in body
    rec_id = body['id']

    g = client.get(f'/records/{rec_id}')
    assert g.status_code == 200
    data = g.json()
    assert data['id'] == rec_id
    assert any(ev['event_type']=='CREATED' for ev in data['events'])

    ret = client.post(f'/records/{rec_id}/retire')
    assert ret.status_code == 201
    ret_body = ret.json()
    assert ret_body['event_type'] == 'RETIRED'

    # second retire should fail with 409
    ret2 = client.post(f'/records/{rec_id}/retire')
    assert ret2.status_code == 409
