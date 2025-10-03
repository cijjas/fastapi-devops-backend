# 🔄 Complete CI/CD Workflow Visualization

## Overview

This document visualizes the complete CI/CD workflow from code push to production deployment.

---

## 🌳 Branch Strategy

```
main (protected)
  ├── feature/add-endpoint ──┐
  ├── feature/fix-bug ───────┤
  └── feature/update-docs ───┴── Merge Requests
```

---

## 📋 Workflow Decision Tree

```
┌─────────────────────────────────────────┐
│  Developer pushes code to branch        │
└─────────────────┬───────────────────────┘
                  │
                  ▼
        ┌─────────────────────┐
        │ Is it a PR/MR?      │
        └──────┬──────┬───────┘
              YES     NO
               │       └──────────────┐
               ▼                      │
    ┌──────────────────────┐         │
    │  PR WORKFLOW         │         │
    │  ===============     │         │
    │  Stage: TEST         │         │
    │  ┌─────────────┐     │         │
    │  │ Unit Tests  │     │         │
    │  └─────────────┘     │         │
    │  ┌─────────────┐     │         │
    │  │ Functional  │     │         │
    │  └─────────────┘     │         │
    │                      │         │
    │  NO BUILD            │         │
    │  NO DEPLOY           │         │
    └──────────────────────┘         │
                                     │
                                     ▼
                          ┌──────────────────┐
                          │ Is it main?      │
                          └────┬──────┬──────┘
                              YES     NO
                               │       └─── (nothing happens)
                               ▼
                    ┌──────────────────────────┐
                    │  MAIN WORKFLOW           │
                    │  ===================     │
                    │                          │
                    │  Stage 1: TEST           │
                    │  ┌──────────────┐        │
                    │  │ Unit Tests   │        │
                    │  ├──────────────┤        │
                    │  │ Functional   │        │
                    │  ├──────────────┤        │
                    │  │ Interface    │        │
                    │  └──────┬───────┘        │
                    │         │                │
                    │    All Pass?             │
                    │         │                │
                    │        YES               │
                    │         │                │
                    │  Stage 2: BUILD          │
                    │  ┌──────────────┐        │
                    │  │ Build Image  │        │
                    │  │ Push ttl.sh  │        │
                    │  │ Show URL     │        │
                    │  └──────┬───────┘        │
                    │         │                │
                    │    Success?              │
                    │         │                │
                    │        YES               │
                    │         │                │
                    │  Stage 3: DEPLOY         │
                    │  ┌──────────────┐        │
                    │  │ Ansible SSH  │        │
                    │  │ Docker Run   │        │
                    │  │ Health Check │        │
                    │  └──────┬───────┘        │
                    │         │                │
                    │         ▼                │
                    │    🎉 DEPLOYED           │
                    └──────────────────────────┘
```

---

## 🧪 Test Workflow Details

### Pull Request Tests

```
┌─────────────────────────────────────────────────────────┐
│                    TEST STAGE (PR)                      │
└─────────────────────────────────────────────────────────┘

┌──────────────────────┐         ┌──────────────────────┐
│  test:unit:mr        │         │  test:functional:mr  │
│  ─────────────       │         │  ──────────────────  │
│                      │         │                      │
│  1. Build test img   │         │  1. Build test img   │
│  2. Start Postgres   │         │  2. Start Postgres   │
│  3. Run unit tests   │         │  3. Run func tests   │
│  4. Cleanup          │         │  4. Cleanup          │
│                      │         │                      │
│  Path: tests/unit    │         │  Path: tests/func    │
└──────────────────────┘         └──────────────────────┘
           │                                  │
           └─────────────┬────────────────────┘
                         ▼
                   ┌──────────┐
                   │ All Pass │
                   └──────────┘
                         │
                         ▼
                 PR can be merged ✓
```

### Main Branch Tests

```
┌─────────────────────────────────────────────────────────┐
│                   TEST STAGE (MAIN)                     │
└─────────────────────────────────────────────────────────┘

┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│test:unit    │  │test:func    │  │test:interface│
│  (main)     │  │  (main)     │  │   (main)     │
└──────┬──────┘  └──────┬──────┘  └──────┬──────┘
       │                │                │
       └────────────────┼────────────────┘
                        │
                   All Pass ✓
                        │
                        ▼
              ┌──────────────────┐
              │  BUILD STAGE     │
              │  ────────────    │
              │                  │
              │  - Build image   │
              │  - Push ttl.sh   │
              │  - Show URL      │
              └────────┬─────────┘
                       │
                  Success ✓
                       │
                       ▼
              ┌──────────────────┐
              │  DEPLOY STAGE    │
              │  ─────────────   │
              │                  │
              │  - Ansible       │
              │  - Docker run    │
              │  - Health check  │
              └────────┬─────────┘
                       │
                       ▼
                🚀 Production
```

---

## 🐳 Container Orchestration

### Test Environment

```
GitLab Runner
└─ Docker-in-Docker (DinD)
   ├─ backend-test:latest ────┐
   │  - Application code       │
   │  - Test suite             │
   │  - Pytest                 │
   │                           │
   └─ postgres-test           │
      - PostgreSQL 16          │
      - Test database          │
      - Network: test-network  │
                               │
   Network: test-network ──────┘
```

### Production Environment

```
Production Server (via SSH)
└─ Docker Engine
   ├─ backend-app (detached) ────┐
   │  - Image: ttl.sh/backend-xxx │
   │  - Port: 8000:8000           │
   │  - Restart: always           │
   │  - Env: /tmp/backend.env     │
   │                              │
   └─ Network: bridge ────────────┘
                 │
                 │ (connects to)
                 ▼
      External PostgreSQL Database
      - Host: DB_HOST
      - Port: DB_PORT
      - User: DB_USERNAME
```

---

## 🔐 Secret Flow Diagram

```
┌─────────────────────────────────────┐
│  GitLab CI/CD Variables             │
│  ─────────────────────────          │
│  - HOST_IP                          │
│  - HOST_PORT                        │
│  - HOST_PRIVATE_KEY                 │
│  - DB_HOST                          │
│  - DB_PORT                          │
│  - DB_USERNAME                      │
│  - DB_PASSWORD                      │
└────────────────┬────────────────────┘
                 │
                 │ Injected as environment variables
                 ▼
┌─────────────────────────────────────┐
│  GitLab Pipeline Job                │
│  ───────────────────                │
│  Environment:                       │
│  - HOST_IP=$HOST_IP                 │
│  - DB_PASSWORD=$DB_PASSWORD         │
│  - etc...                           │
└────────────────┬────────────────────┘
                 │
                 │ Passed to Ansible
                 ▼
┌─────────────────────────────────────┐
│  Ansible Playbook Variables         │
│  ──────────────────────────         │
│  db_host: "{{ lookup('env', ...)}}" │
│  db_password: "{{ lookup(...)  }}"  │
└────────────────┬────────────────────┘
                 │
                 │ SSH to server
                 ▼
┌─────────────────────────────────────┐
│  Server: /tmp/backend.env           │
│  ─────────────────────────          │
│  DATABASE_HOST=<DB_HOST>            │
│  DATABASE_PASSWORD=<DB_PASSWORD>    │
│  SECRET_KEY=<SECRET_KEY>            │
└────────────────┬────────────────────┘
                 │
                 │ Mounted to container
                 ▼
┌─────────────────────────────────────┐
│  Docker Container Environment       │
│  ────────────────────────           │
│  (Application reads from env vars)  │
└─────────────────────────────────────┘
```

---

## 🚀 Deployment Flow (Detailed)

```
┌──────────────────────────────────────────────────────────┐
│  STEP 1: Build Stage Completes                           │
│  ──────────────────────────────                          │
│  ✓ Image: ttl.sh/backend-abc1234:1h                      │
│  ✓ Pushed to registry                                    │
│  ✓ URL displayed in logs                                 │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────┐
│  STEP 2: Deploy Stage Starts                             │
│  ────────────────────────                                │
│  Image: python:3.13-slim                                 │
│  Install:                                                │
│    - openssh-client                                      │
│    - ansible                                             │
│    - docker (Python library)                             │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────┐
│  STEP 3: Configure SSH                                   │
│  ──────────────────                                      │
│  1. Create /tmp/ssh_key from HOST_PRIVATE_KEY            │
│  2. Set permissions: chmod 600                           │
│  3. Create dynamic inventory.ini with HOST_IP/PORT       │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────┐
│  STEP 4: Execute Ansible Playbook                        │
│  ────────────────────────────────                        │
│  ansible-playbook -i inventory.ini playbook.yml \        │
│    -e "TTL_IMAGE=..." \                                  │
│    -e "DB_HOST=..." \                                    │
│    -e "DB_PASSWORD=..." \                                │
│    -e "..."                                              │
└────────────────────┬─────────────────────────────────────┘
                     │
                     │ SSH Connection
                     ▼
┌──────────────────────────────────────────────────────────┐
│  PRODUCTION SERVER (SSH via Ansible)                     │
└──────────────────────────────────────────────────────────┘
                     │
┌────────────────────┴─────────────────────────────────────┐
│  TASK 1: Ensure Docker installed                         │
│  ─────────────────────────────                           │
│  apt-get install -y docker.io                            │
└────────────────────┬─────────────────────────────────────┘
                     ▼
┌──────────────────────────────────────────────────────────┐
│  TASK 2: Start Docker service                            │
│  ──────────────────────────                              │
│  systemctl start docker                                  │
│  systemctl enable docker                                 │
└────────────────────┬─────────────────────────────────────┘
                     ▼
┌──────────────────────────────────────────────────────────┐
│  TASK 3: Stop old container                              │
│  ──────────────────────                                  │
│  docker stop backend-app                                 │
│  docker rm backend-app                                   │
└────────────────────┬─────────────────────────────────────┘
                     ▼
┌──────────────────────────────────────────────────────────┐
│  TASK 4: Pull new image                                  │
│  ──────────────────────                                  │
│  docker pull ttl.sh/backend-abc1234:1h                   │
└────────────────────┬─────────────────────────────────────┘
                     ▼
┌──────────────────────────────────────────────────────────┐
│  TASK 5: Create .env file                                │
│  ───────────────────────                                 │
│  /tmp/backend.env:                                       │
│    DATABASE_HOST={{ db_host }}                           │
│    DATABASE_PASSWORD={{ db_password }}                   │
│    SECRET_KEY={{ secret_key }}                           │
│    ...                                                   │
└────────────────────┬─────────────────────────────────────┘
                     ▼
┌──────────────────────────────────────────────────────────┐
│  TASK 6: Run new container                               │
│  ──────────────────────                                  │
│  docker run --name backend-app \                         │
│             --detach \                                   │
│             --restart always \                           │
│             -p 8000:8000 \                               │
│             --env-file /tmp/backend.env \                │
│             ttl.sh/backend-abc1234:1h                    │
└────────────────────┬─────────────────────────────────────┘
                     ▼
┌──────────────────────────────────────────────────────────┐
│  TASK 7: Wait for health check                           │
│  ──────────────────────────                              │
│  uri:                                                    │
│    url: http://localhost:8000/health                     │
│    status_code: 200                                      │
│  retries: 10                                             │
│  delay: 5                                                │
└────────────────────┬─────────────────────────────────────┘
                     │
                     ▼
┌──────────────────────────────────────────────────────────┐
│  TASK 8: Display deployment status                       │
│  ─────────────────────────────────                       │
│  Application deployed successfully at:                   │
│  http://<HOST_IP>:8000                                   │
└──────────────────────────────────────────────────────────┘
                     │
                     ▼
               ✅ DEPLOYMENT COMPLETE
```

---

## 📊 Pipeline Stage Dependencies

```
Merge Request Flow:
──────────────────────

┌────────────────┐
│  test:unit:mr  │ ←── only: merge_requests
└────────────────┘

┌─────────────────────┐
│ test:functional:mr  │ ←── only: merge_requests
└─────────────────────┘

(No further stages)


Main Branch Flow:
─────────────────

┌────────────────┐
│ test:unit:main │ ←── only: main
└───────┬────────┘
        │
        ├───────┐
        │       │
┌───────┴──────────┐     ┌─────────────────────┐
│test:func:main    │     │ test:interface:main │
└───────┬──────────┘     └──────────┬──────────┘
        │                           │
        └──────────┬────────────────┘
                   │
                   │ needs: [all three tests]
                   ▼
          ┌────────────────┐
          │  build:image   │ ←── only: main, when: on_success
          └────────┬───────┘
                   │
                   │ needs: [all tests + build]
                   ▼
        ┌──────────────────────┐
        │  deploy:production   │ ←── only: main, when: on_success
        └──────────────────────┘
```

---

## 🎯 Success Indicators

### Pipeline Execution

```
Feature Branch PR:
✅ test:unit:mr      → PASSED
✅ test:functional:mr → PASSED
⚪ build:image        → SKIPPED (not on main)
⚪ deploy:production  → SKIPPED (not on main)

Main Branch Merge:
✅ test:unit:main       → PASSED
✅ test:functional:main → PASSED
✅ test:interface:main  → PASSED
✅ build:image          → PASSED (shows image URL)
✅ deploy:production    → PASSED (shows deployment URL)
```

### Server State

```bash
# Container Status
$ docker ps
CONTAINER ID   IMAGE                         STATUS         PORTS
abc123...      ttl.sh/backend-xxx:1h        Up 2 minutes   0.0.0.0:8000->8000/tcp

# Health Check
$ curl http://localhost:8000/health
{"status":"healthy"}

# Environment File
$ cat /tmp/backend.env
DATABASE_HOST=db.example.com
DATABASE_PASSWORD=***
SECRET_KEY=***
(and more...)

# Logs
$ docker logs backend-app
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

## 🔄 Rollback Strategy

In case of deployment failure:

```
1. SSH to server
   ssh -i key root@HOST_IP -p HOST_PORT

2. Check container status
   docker ps -a

3. View logs
   docker logs backend-app

4. Stop problematic container
   docker stop backend-app

5. Re-run previous image (if available)
   docker run --name backend-app \
     --detach --restart always \
     -p 8000:8000 \
     --env-file /tmp/backend.env \
     ttl.sh/backend-PREVIOUS-SHA:1h

6. Or trigger pipeline re-run in GitLab
```

---

## 📈 Monitoring & Verification

### Continuous Verification

```
┌─────────────────────────────────────┐
│  External Monitoring (Optional)     │
│  ─────────────────────────          │
│                                     │
│  while true; do                     │
│    curl http://HOST_IP:8000/health  │
│    sleep 60                         │
│  done                               │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│  Container Auto-Restart             │
│  ─────────────────────              │
│                                     │
│  Restart Policy: always             │
│  - On failure → restart             │
│  - On reboot → restart              │
└─────────────────────────────────────┘
```

---

## 🎓 Key Takeaways

1. **Separation of Concerns**
   - Test stage validates code quality
   - Build stage creates deployable artifact
   - Deploy stage handles infrastructure

2. **Security**
   - Secrets never in code
   - SSH key-based authentication
   - Environment variables isolated

3. **Reliability**
   - Health checks verify deployment
   - Auto-restart on failure
   - Idempotent Ansible playbook

4. **Traceability**
   - Image tagged with commit SHA
   - Pipeline logs show all steps
   - Deployment URL displayed

---

**This workflow ensures reliable, secure, and traceable deployments! 🚀**

