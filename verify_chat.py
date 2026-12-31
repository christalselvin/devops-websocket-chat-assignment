from fastapi.testclient import TestClient
from app.main import app

with TestClient(app) as client:
    with client.websocket_connect("/ws") as alice:
        assert [alice.receive_json()["type"] for _ in range(3)] == ["system", "system", "stats"]
        with client.websocket_connect("/ws") as bob:
            for _ in range(3):
                bob.receive_json()
            alice.receive_json()
            assert alice.receive_json()["count"] == 2
            alice.send_text("hello")
            assert alice.receive_json()["isSelf"]
            message = bob.receive_json()
            assert message["message"] == "hello" and not message["isSelf"]
        alice.receive_json()
        assert alice.receive_json()["count"] == 1
print("Two-client broadcast and disconnect checks passed")
