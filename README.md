# WebSocket chat on AWS EC2

[![Checks](https://github.com/christalselvin/devops-websocket-chat-assignment/actions/workflows/checks.yml/badge.svg?branch=docs%2Fwebsocket-portfolio-walkthrough)](https://github.com/christalselvin/devops-websocket-chat-assignment/actions/workflows/checks.yml)

**Deployment troubleshooting case study** · Docker Compose, Nginx, FastAPI and GitHub Actions

The goal was to restore real-time chat without changing the backend application logic. A successful page load only verified static file delivery. The WebSocket handshake needed a separate check.

## Request path

```mermaid
flowchart TD
    A[Browser] --> B[Nginx on port 80]
    B -->|GET /| C[Read-only frontend mount]
    B -->|Upgrade /ws| D[FastAPI on backend port 8000]
    D -->|WebSocket messages| B
```

## What I changed

| Symptom | Cause | Fix |
| --- | --- | --- |
| Missing chat page | Frontend assets unavailable inside Nginx | Mount the frontend directory read-only in [Compose](docker-compose.yml). |
| Backend unreachable | Uvicorn bound only to loopback | Bind to all container interfaces in the [Dockerfile](Dockerfile). |
| Proxy connection failure | Localhost inside Nginx referred to Nginx itself | Route to the Compose service at `backend:8000` in [nginx.conf](nginx.conf). |
| WebSocket handshake failure | Missing upgrade headers | Use HTTP/1.1 and forward the Upgrade and Connection headers. |

## Reproduce locally

Use an isolated Docker host with Compose v2 and port 80 available. The demo publishes HTTP on all host interfaces.

```sh
docker compose config --quiet
docker compose up -d --build
docker compose ps
curl -fsS http://localhost/ > /dev/null
```

Open http://localhost/ in two tabs. Check that the browser network panel shows **101 Switching Protocols** for `/ws`. Send a message in one tab and check the other. If delivery fails, inspect `docker compose logs nginx backend`. Stop the demo with `docker compose down`.

## Test the backend without EC2

In a Python virtual environment, run `python -m pip install -r app/requirements.txt httpx` and `python verify_chat.py`. The check connects two clients to the app in memory and verifies broadcast delivery, sender identity and the viewer count after disconnect. This does not exercise the Nginx proxy.

## Deployment boundary

The [EC2 workflow](.github/workflows/deploy.yml) runs on pushes to main. It pulls the repository, stops the stack and rebuilds it on the host. This can interrupt active sessions. The local walkthrough needs no cloud account.

For a public deployment, add TLS and use secure WebSockets. Multiple backend replicas would also need a shared messaging layer.

[Christal Selvin · DevOps portfolio](https://github.com/christalselvin)
