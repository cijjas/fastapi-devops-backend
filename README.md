# DevOps Exam - Backend Deployment

## 🎯 Project Overview

This project implements a complete CI/CD pipeline for a FastAPI backend application using GitLab, Docker, and Ansible.

**✅ Deployment Status: FULLY FUNCTIONAL** 🚀

## 🏗️ Architecture

- **Backend**: FastAPI application with PostgreSQL database
- **CI/CD**: GitLab pipeline with automated testing and deployment
- **Containerization**: Docker with separate production and testing images
- **Deployment**: Ansible playbook for automated server provisioning
- **Testing**: Unit, functional, and interface tests

## 🚀 Pipeline Stages

### 1. **Test Stage** (on PR)
- Unit tests
- Functional tests

### 2. **Test Stage** (on main branch)
- Unit tests
- Functional tests
- Interface tests

### 3. **Build Stage**
- Build production Docker image
- Push to ttl.sh registry

### 4. **Deploy Stage**
- Deploy to production server using Ansible
- Configure environment variables
- Health check verification

## 🛠️ Local Development

### Prerequisites
- Docker
- Python 3.13+
- GitLab Runner (for local deployment testing)

### Setup
1. Clone the repository
2. Install dependencies: `pip install -e .`
3. Run tests: `pytest`
4. Start local server: `uvicorn src.main:app --reload`

## 🧪 Testing

The project includes three types of tests:

- **Unit Tests**: Test individual components in isolation
- **Functional Tests**: Test complete workflows with database
- **Interface Tests**: Test HTTP endpoints end-to-end

## 🚢 Deployment

The deployment process:

1. **Trigger**: Merge to main branch
2. **Build**: Create Docker image and push to registry
3. **Deploy**: Use Ansible to deploy to production server
4. **Verify**: Health check to ensure deployment success

## 📋 Environment Variables

**⚠️ IMPORTANT: All variables below MUST be configured as GitLab CI/CD Variables (Settings → CI/CD → Variables)**

**DO NOT hardcode these values in the pipeline!**

Required variables for deployment:

### Server Configuration
- `HOST_IP`: Production server IP address
- `HOST_PORT`: SSH port (usually 22)
- `HOST_PRIVATE_KEY`: SSH private key for server access

### Database Configuration
- `DB_HOST`: Database host (e.g., postgres-prod or external DB)
- `DB_PORT`: Database port (default: 5432)
- `DB_USERNAME`: Database username
- `DB_PASSWORD`: Database password

### Application Configuration
- `SECRET_KEY`: Application secret key for JWT tokens (min 32 characters)

**Note:** Test variables (TEST_POSTGRES_USER, etc.) are hardcoded in the pipeline and are safe since they're only used in ephemeral test containers.

## 🔧 Local Testing Server

For local deployment testing:

```bash
# Start test server
./setup-test-server.sh

# Test deployment
./test-deployment.sh

# Cleanup
./cleanup-test-server.sh
```

### GitLab Runner Setup

To run deployments locally, you need to configure a GitLab Runner:

```bash
# Install GitLab Runner (macOS)
brew install gitlab-runner

# Register runner
gitlab-runner register

# Start runner
gitlab-runner run
```

## 📊 Health Check

The application exposes a health check endpoint:

```
GET /health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "test-1": true
}
```

## 🎓 Exam Criteria

This project fulfills all exam requirements:

- ✅ Dockerfiles for production and testing
- ✅ Automated testing on PR and main branch
- ✅ Image deployment to ttl.sh
- ✅ Ansible deployment to production server
- ✅ Environment variables as secrets
- ✅ URL display in pipeline

## 📝 Notes

- The pipeline uses a local GitLab Runner for deployment jobs
- SSH keys are configured for secure server access
- All sensitive data is stored as GitLab CI/CD variables
- The application runs in detached Docker containers (not docker-compose)

---

**Created for DevOps Exam - ITBA**