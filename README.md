# DevOps Engineering Assignment: Real-Time Chat Application

## Live Demo
http://3.236.23.231

---

## Project Overview
This project is a real-time WebSocket chat application deployed using Docker, Docker Compose, Nginx, and AWS EC2.

The goal of this assignment was to debug and fix a broken containerized deployment setup without modifying the backend application logic. The issues were primarily related to container networking, reverse proxy configuration, and WebSocket handling.

---

## Tech Stack
- Docker
- Docker Compose
- Nginx
- FastAPI (Backend)
- WebSocket
- AWS EC2
- GitHub Actions (CI/CD)

---

## Architecture

```text
User Browser
      ↓
AWS EC2 Public IP (Port 80)
      ↓
Nginx Container
      ├── Serves Frontend (HTML/CSS/JS)
      └── Proxies /ws → Backend
                      ↓
             FastAPI Backend Container
Issues Identified and Fixes
1. Backend Binding Issue (Container Networking)

Problem:
The FastAPI application was running on 127.0.0.1:8000, making it inaccessible from other containers.

Fix:
Updated the Dockerfile to run the application on:

0.0.0.0:8000

Result:
Enabled communication between Nginx and backend container.

2. Frontend Not Loading (Volume Mount Issue)

Problem:
Nginx was not serving the frontend because the frontend/ directory was not mounted into the container.

Fix:
Updated docker-compose.yml:

volumes:
  - ./frontend:/usr/share/nginx/html:ro

Result:
Frontend UI is now correctly served by Nginx.

3. WebSocket Connection Failure (Reverse Proxy Issue)

Problem:
Nginx was incorrectly proxying WebSocket requests to localhost:8000.

Fix:
Updated nginx.conf to use Docker service name:

upstream backend_app {
    server backend:8000;
}
proxy_pass http://backend_app/ws;

Result:
Correct routing of WebSocket traffic inside Docker network.

4. Missing WebSocket Upgrade Headers

Problem:
WebSocket connection failed because required headers were missing.

Fix:
Added:

proxy_http_version 1.1;
proxy_set_header Upgrade $http_upgrade;
proxy_set_header Connection "upgrade";

Result:
Successful WebSocket connection and real-time chat functionality.

Docker Networking Explanation

Docker Compose creates a shared network where services can communicate using service names.

backend → accessible as backend:8000
nginx → communicates with backend via internal network

This avoids using localhost between containers.

Nginx Reverse Proxy Explanation

Nginx acts as the entry point for all incoming traffic:

Serves frontend static files
Routes /ws requests to backend
Handles WebSocket upgrade
WebSocket Handling

WebSockets require HTTP upgrade headers. Without these:

UI loads
but connection stays Disconnected

Proper headers enable persistent real-time communication.

Deployment (AWS EC2)
Steps:
Created EC2 Ubuntu instance
Installed:
Docker
Docker Compose
Git
Cloned repository
Ran:
docker compose up -d --build
Opened port 80 in security group
Accessed application via public IP
CI/CD Pipeline (GitHub Actions)

A GitHub Actions workflow automates deployment.

Workflow:

On every push to main:

SSH into EC2
Pull latest code
Rebuild containers
Restart application
Workflow file:
.github/workflows/deploy.yml
How to Run
Clone repo
git clone https://github.com/christalselvin/devops-websocket-chat-assignment.git
cd devops-websocket-chat-assignment
Run application
docker compose up -d --build
Access
http://localhost
Validation
Frontend loads successfully
WebSocket shows Connected
Multiple browser tabs communicate in real-time
CI/CD deployment works on push

## Bonus Improvements (Optional)

Although not required for the core assignment, the following production-grade improvements are recommended for a real-world deployment.

---

### 1. HTTPS with Domain + Let's Encrypt
In a production environment, the application should be exposed securely over HTTPS instead of plain HTTP.

**Recommended approach:**
- Point a domain name to the EC2 public IP
- Use Nginx as reverse proxy
- Install Certbot
- Generate a free SSL certificate using Let's Encrypt

**Benefit:**
- Encrypted traffic
- Secure WebSocket communication using `wss://`
- Better production readiness

---

### 2. Monitoring
Basic monitoring can be added to observe system and container health.

**Recommended tools:**
- **Netdata** → lightweight server and container monitoring
- **Grafana + Prometheus** → advanced metrics and dashboards

**Useful metrics to monitor:**
- CPU usage
- Memory usage
- Docker container status
- Network traffic
- Nginx and backend availability

**Benefit:**
- Easier troubleshooting
- Better operational visibility
- Production monitoring support

---

### 3. Redis Container
Redis can be introduced as an optional improvement for scaling and message handling.

**Possible use cases:**
- Shared pub/sub system for WebSocket messages
- Session or connection state tracking
- Temporary caching

**Why it helps:**
In a single-container backend setup, messages stay within one backend instance.  
If the application is scaled to multiple backend containers, Redis can help synchronize messages across all instances.

---

### 4. Load Balancer Architecture
For higher availability, the application can be deployed behind a load balancer.

**Suggested production architecture:**

```text
Users
   ↓
AWS Load Balancer
   ↓
Nginx / Reverse Proxy Layer
   ↓
Multiple FastAPI Backend Containers


Author:
Christal Selvin
