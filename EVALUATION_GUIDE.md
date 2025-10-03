# 📋 Evaluation Guide for Professor

This guide helps you quickly evaluate the DevOps exam project.

---

## ⚡ Quick Evaluation Steps

### Step 1: Fork & Configure (5 minutes)

1. **Fork the repository** on GitLab
   - Go to project page
   - Click "Fork"
   - Create fork in your namespace

2. **Configure CI/CD Variables**
   - Go to: `Settings → CI/CD → Variables`
   - Add the following variables (all as **Protected**):

| Variable Name | Example Value | Notes |
|--------------|---------------|-------|
| `HOST_IP` | `192.168.1.100` | Your server IP |
| `HOST_PORT` | `22` | SSH port |
| `HOST_PRIVATE_KEY` | `-----BEGIN...` | Full private key with headers |
| `DB_HOST` | `db.example.com` | Database host |
| `DB_PORT` | `5432` | Database port |
| `DB_USERNAME` | `postgres` | DB username (mark as Masked) |
| `DB_PASSWORD` | `your_password` | DB password (mark as Masked) |

**⚠️ Important:**
- `HOST_PRIVATE_KEY` must include `-----BEGIN` and `-----END` lines
- Mark passwords as **Masked** for security
- All variables should be **Protected** (only run on protected branches)

---

### Step 2: Prepare Server (10 minutes)

You need an Ubuntu server with Docker and SSH access. You can use:
- ☁️ Cloud VM (AWS, DigitalOcean, etc.)
- 🐳 Local Docker container running Ubuntu + SSH
- 💻 Local Ubuntu VM

#### Option A: Quick Docker Test Server (Recommended for Testing)

```bash
# Create an Ubuntu container with SSH and Docker
docker run -d \
  --name devops-test-server \
  --privileged \
  -p 2222:22 \
  -p 8000:8000 \
  ubuntu:22.04 \
  /bin/bash -c "
    apt-get update && \
    apt-get install -y openssh-server docker.io sudo && \
    mkdir -p /var/run/sshd && \
    echo 'root:devops123' | chpasswd && \
    sed -i 's/#PermitRootLogin prohibit-password/PermitRootLogin yes/' /etc/ssh/sshd_config && \
    systemctl enable ssh && \
    service ssh start && \
    service docker start && \
    tail -f /dev/null
  "

# Generate SSH key pair
ssh-keygen -t ed25519 -f ./devops_key -N ""

# Copy public key to server
docker exec devops-test-server mkdir -p /root/.ssh
docker exec devops-test-server bash -c "echo '$(cat devops_key.pub)' >> /root/.ssh/authorized_keys"
docker exec devops-test-server chmod 600 /root/.ssh/authorized_keys

# Test SSH connection
ssh -i ./devops_key -p 2222 root@localhost
```

**Then in GitLab Variables:**
- `HOST_IP`: `your-docker-host-ip` (or use ngrok for localhost)
- `HOST_PORT`: `2222`
- `HOST_PRIVATE_KEY`: Copy content from `cat ./devops_key`

#### Option B: Cloud Server Setup

```bash
# SSH to your server
ssh root@your-server-ip

# Install Docker
apt update
apt install -y docker.io
systemctl start docker
systemctl enable docker

# Add your SSH public key
mkdir -p ~/.ssh
echo "YOUR_PUBLIC_KEY" >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys

# Verify Docker is running
docker ps
```

#### Database Setup

You need a PostgreSQL database accessible from the server. Options:

**Option 1: Local PostgreSQL on Server**
```bash
docker run -d \
  --name postgres-prod \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=your_password \
  -e POSTGRES_DB=app_db \
  -p 5432:5432 \
  postgres:16-alpine
```

Then set:
- `DB_HOST`: `172.17.0.1` (Docker host IP) or `localhost`
- `DB_PORT`: `5432`
- `DB_USERNAME`: `postgres`
- `DB_PASSWORD`: `your_password`

**Option 2: External Database**
Use any PostgreSQL instance and configure variables accordingly.

---

### Step 3: Test PR Workflow (5 minutes)

1. **Create a feature branch:**
```bash
git checkout -b test-pr
```

2. **Make a small change:**
```bash
# Edit any file, e.g., update the welcome message
echo "# PR Test $(date)" >> src/main.py
git add .
git commit -m "test: verify PR workflow"
git push origin test-pr
```

3. **Create Merge Request:**
   - Go to GitLab → Merge Requests → New Merge Request
   - Source: `test-pr` → Target: `main`
   - Create MR

4. **Verify Pipeline Execution:**
   - Click on Pipeline link in MR
   - Expected stages: **TEST only**
   - Expected jobs:
     - ✅ `test:unit:mr` (should pass)
     - ✅ `test:functional:mr` (should pass)
   - **Build and Deploy stages should NOT run**

**✅ Success Criteria:**
- [x] Only test stage executes
- [x] Unit tests pass
- [x] Functional tests pass
- [x] Build stage skipped
- [x] Deploy stage skipped

---

### Step 4: Test Main Workflow (10 minutes)

1. **Merge the MR:**
   - In GitLab, click "Merge" on the Merge Request
   - Wait for pipeline to start

2. **Monitor Pipeline:**
   - Go to CI/CD → Pipelines
   - Click on the latest pipeline
   
3. **Verify All Stages Execute:**

   **STAGE 1: Test ✅**
   - `test:unit:main` → Should pass
   - `test:functional:main` → Should pass
   - `test:interface:main` → Should pass
   
   **STAGE 2: Build ✅**
   - `build:image` → Should pass
   - Click on job logs
   - **Verify image URL is displayed:**
     ```
     ==========================================
     Image URL: ttl.sh/backend-abc1234:1h
     ==========================================
     ```
   
   **STAGE 3: Deploy ✅**
   - `deploy:production` → Should pass
   - Click on job logs
   - Verify Ansible execution:
     ```
     TASK [Pull the new Docker image]
     TASK [Create .env file on the server]
     TASK [Run the new Docker container]
     TASK [Wait for application to be healthy]
     ```

4. **Verify Deployment Success:**
```bash
# From your machine
curl http://<HOST_IP>:8000/health
# Expected: {"status":"healthy"}

curl http://<HOST_IP>:8000/
# Expected: {"message":"Welcome to FastAPI application - test update 1"}

curl http://<HOST_IP>:8000/docs
# Expected: HTML page with API documentation
```

**✅ Success Criteria:**
- [x] All test stages pass (unit, functional, interface)
- [x] Image builds successfully
- [x] Image URL is displayed in logs
- [x] Image is pushed to ttl.sh
- [x] Ansible playbook executes without errors
- [x] Container runs on server
- [x] Health check endpoint returns 200
- [x] Application is accessible via HTTP

---

### Step 5: Verify Server State (5 minutes)

SSH to the server and verify the deployment:

```bash
# SSH to server
ssh -i <your-key> root@<HOST_IP> -p <HOST_PORT>

# Check running container
docker ps
# Expected output:
# CONTAINER ID   IMAGE                        STATUS    PORTS
# abc123...      ttl.sh/backend-xxx:1h       Up        0.0.0.0:8000->8000/tcp

# Check container logs
docker logs backend-app
# Should show uvicorn startup logs

# Check environment file was created
cat /tmp/backend.env
# Should contain database credentials and settings

# Verify container restart policy
docker inspect backend-app | grep -A 5 RestartPolicy
# Should show: "Name": "always"

# Test health endpoint locally
curl http://localhost:8000/health
# Expected: {"status":"healthy"}
```

**✅ Success Criteria:**
- [x] Container is running
- [x] Container name is `backend-app`
- [x] Image is from ttl.sh
- [x] Port 8000 is mapped
- [x] Restart policy is `always`
- [x] `.env` file exists with secrets
- [x] Application responds to health checks

---

## 📊 Evaluation Scorecard

### 1. Dockerfiles (1 point)

| Criterion | Points | Status |
|-----------|--------|--------|
| Production Dockerfile exists | 0.5 | ⬜ |
| Testing Dockerfile exists | 0.5 | ⬜ |
| **Total** | **1.0** | |

**Verification:**
```bash
# Check files exist
ls -la Dockerfile Dockerfile.test

# Check production doesn't include tests
grep -q "tests/" Dockerfile && echo "FAIL" || echo "PASS"

# Check test includes dev dependencies
grep -q "group dev" Dockerfile.test && echo "PASS" || echo "FAIL"
```

---

### 2. PR Testing (1 point)

| Criterion | Points | Status |
|-----------|--------|--------|
| Unit tests run on PR | 0.5 | ⬜ |
| Functional tests run on PR | 0.5 | ⬜ |
| Tests use test container | bonus | ⬜ |
| Tests in separate jobs | bonus | ⬜ |
| **Total** | **1.0** | |

**Verification:**
- Create PR and check pipeline
- Verify two jobs: `test:unit:mr` and `test:functional:mr`
- Check job logs use Docker test container

---

### 3. Main Branch Testing (1 point)

| Criterion | Points | Status |
|-----------|--------|--------|
| Unit tests run on main | 0.33 | ⬜ |
| Functional tests run on main | 0.33 | ⬜ |
| Interface tests run on main | 0.34 | ⬜ |
| All separate jobs | bonus | ⬜ |
| **Total** | **1.0** | |

**Verification:**
- Merge PR and check pipeline
- Verify three jobs: `test:unit:main`, `test:functional:main`, `test:interface:main`

---

### 4. Build & Push to ttl.sh (1 point)

| Criterion | Points | Status |
|-----------|--------|--------|
| Builds after tests pass | 0.25 | ⬜ |
| Pushes to ttl.sh | 0.25 | ⬜ |
| Displays image URL | 0.5 | ⬜ |
| **Total** | **1.0** | |

**Verification:**
- Check `build:image` job in pipeline
- Verify "needs:" clause depends on all tests
- Check logs for image URL display

---

### 5. Ansible Deployment (1.5 points)

| Criterion | Points | Status |
|-----------|--------|--------|
| Uses Ansible | 0.2 | ⬜ |
| Uses `docker run --detach` | 0.3 | ⬜ |
| Secrets from pipeline | 0.3 | ⬜ |
| Creates .env on server | 0.3 | ⬜ |
| Uses correct variable names | 0.2 | ⬜ |
| SSH with private key | 0.2 | ⬜ |
| **Total** | **1.5** | |

**Verification:**
```bash
# Check playbook uses docker_container
grep "docker_container" ansible/playbook.yml

# Check variables are from env
grep "lookup('env'" ansible/playbook.yml

# Check .env file is created
ssh root@server "cat /tmp/backend.env"

# Verify docker run (not docker-compose)
ssh root@server "docker ps --format '{{.Command}}'"
```

---

### 6. Display Image URL (0.5 points)

| Criterion | Points | Status |
|-----------|--------|--------|
| Image URL shown in logs | 0.5 | ⬜ |
| **Total** | **0.5** | |

**Verification:**
- Check `build:image` job logs
- Look for section with image URL

---

## 🎯 Final Score

| Category | Points | Earned |
|----------|--------|--------|
| Dockerfiles | 1.0 | ___ |
| PR Testing | 1.0 | ___ |
| Main Testing | 1.0 | ___ |
| Build & Push | 1.0 | ___ |
| Ansible Deploy | 1.5 | ___ |
| Display URL | 0.5 | ___ |
| **TOTAL** | **6.0** | **___** |

Note: Maximum is 5.0 points, but project can earn up to 6.0 for excellence.

---

## 🐛 Troubleshooting Common Issues

### Tests fail in CI/CD
```bash
# Check Docker-in-Docker is enabled
# Verify runner configuration allows privileged mode
```

### SSH connection fails
```bash
# Verify HOST_PRIVATE_KEY includes headers
# Check server allows root login
# Test SSH manually:
ssh -i key_file root@HOST_IP -p HOST_PORT
```

### Container doesn't start
```bash
# Check database is accessible
ssh root@server
docker logs backend-app
# Look for connection errors
```

### Health check fails
```bash
# Check port is accessible
telnet HOST_IP 8000

# Check container logs
ssh root@server "docker logs backend-app"
```

### Image not found
```bash
# ttl.sh images expire in 1 hour
# Re-run pipeline to push new image
```

---

## ✅ Expected Results Summary

When everything works correctly:

1. **PR Creation:**
   - 2 test jobs run (unit + functional)
   - No deployment
   - Green pipeline

2. **PR Merge to Main:**
   - 3 test jobs run (unit + functional + interface)
   - 1 build job (pushes to ttl.sh, shows URL)
   - 1 deploy job (Ansible deploys via SSH)
   - Application accessible at `http://HOST_IP:8000`

3. **Server State:**
   - Container `backend-app` running
   - Image from `ttl.sh/backend-xxx:1h`
   - Port 8000 exposed
   - Restart policy: always
   - .env file with secrets
   - Health endpoint returns 200

---

## 📞 Support

If you encounter issues during evaluation:

1. Check the `ARCHITECTURE.md` for detailed component information
2. Review `.gitlab-ci.yml` for pipeline configuration
3. Check `ansible/playbook.yml` for deployment steps
4. Verify all 7 secrets are configured correctly

**Common Mistakes:**
- ❌ Forgetting to add all 7 variables
- ❌ Private key without BEGIN/END headers
- ❌ Server doesn't have Docker installed
- ❌ Database not accessible from server
- ❌ Firewall blocking port 8000

**Quick Fixes:**
- ✅ Double-check variable names (exact spelling)
- ✅ Ensure server has Docker running
- ✅ Test SSH connection manually first
- ✅ Verify database connectivity

---

**Good luck with the evaluation! 🚀**

