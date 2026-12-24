from fastapi.testclient import TestClient
from sentinelmesh.api.main import app, EVENTS, INCIDENTS, APPROVALS

client = TestClient(app)


def setup_function():
    EVENTS.clear(); INCIDENTS.clear(); APPROVALS.clear()


def test_health():
    assert client.get('/health').json()['status'] == 'ok'


def test_mcp_authorization_default_deny():
    response = client.post('/api/v1/mcp/authorize', json={
        'workload_id':'spiffe://sentinelmesh.local/workload/demo-agent',
        'tool_name':'export_all','requested_action':'read','arguments':{}
    })
    assert response.status_code == 200
    assert response.json()['authorization']['decision'] == 'deny'
    assert response.json()['execution_performed'] is False


def test_event_detection_and_analysis():
    for _ in range(5):
        client.post('/api/v1/events', json={'event_type':'failed_login','source':'auth','severity':'medium','description':'bad login','actor_id':'user-9'})
    result = client.post('/api/v1/incidents/detect').json()
    assert result['incidents_created'] == 1
    incident_id = result['incidents'][0]['incident_id']
    analysis = client.get(f'/api/v1/incidents/{incident_id}/analysis').json()
    assert analysis['evidence']
    assert analysis['requires_human_approval'] is True


def test_detection_is_idempotent_for_same_event_batch():
    for _ in range(5):
        client.post('/api/v1/events', json={'event_type':'failed_login','source':'auth','severity':'medium','description':'bad login','actor_id':'repeat-user'})
    first = client.post('/api/v1/incidents/detect').json()
    second = client.post('/api/v1/incidents/detect').json()
    assert first['incidents_created'] == 1
    assert second['incidents_created'] == 0
