# DevOps Exam - FastAPI CI/CD Project

A complete FastAPI application with automated testing and deployment using GitLab CI/CD.

## Project Overview

This project demonstrates a complete DevOps workflow including:
- ✅ Automated testing on Pull Requests (Unit + Functional tests)
- ✅ Comprehensive testing on main branch merge (Unit + Functional + Interface tests)
- ✅ Automated deployment to production server via SSH after tests pass

## Quick Start

### Local Development

1. Install dependencies:
   ```bash
   pip install uv
   uv pip install -e .
   ```

2. Configure environment:
   ```bash
   cp env.example .env
   # Edit .env with your settings
   ```

3. Start database:
   ```bash
   docker-compose up -d
   ```

4. Run the application:
   ```bash
   ./start.sh
   ```

5. Access the API:
   - Health check: http://localhost:8000/health
   - API docs: http://localhost:8000/docs

6. Stop the application:
   ```bash
   ./stop.sh
   ```

## GitLab CI/CD Pipeline

### Workflow

**On Pull Request (Merge Request):**
- Runs Unit tests ✓
- Runs Functional tests ✓
- Does NOT deploy

**On Merge to Main:**
- Runs Unit tests ✓
- Runs Functional tests ✓
- Runs Interface tests ✓
- Deploys to ttl.sh (temporary registry) ✓
- Deploys to production server via SSH ✓

### Required GitLab CI/CD Variables

**⚠️ IMPORTANT: Configure these variables in GitLab before merging to main**

Go to: `Settings → CI/CD → Variables` and add:

| Variable | Description | Type | Example |
|----------|-------------|------|---------|
| `HOST_PRIVATE_KEY` | Private SSH key for server access | Protected + Masked | (key content) |
| `HOST_IP` | Server IP address | Protected | `192.168.1.100` |
| `HOST_PORT` | SSH port | Protected | `22` |
| `DB_HOST` | Database host | Protected | `your-db-host` |
| `DB_PORT` | Database port | Protected | `5432` |
| `DB_USERNAME` | Database username | Protected + Masked | `postgres` |
| `DB_PASSWORD` | Database password | Protected + Masked | `your-db-password` |

### How to Generate SSH Keys

```bash
# Generate a new SSH key pair
ssh-keygen -t ed25519 -C "gitlab-ci-deployment" -f ~/.ssh/gitlab_deploy_key

# Copy the public key to your server
ssh-copy-id -i ~/.ssh/gitlab_deploy_key.pub user@server-ip

# Add the PRIVATE key to GitLab CI/CD variables
cat ~/.ssh/gitlab_deploy_key
# Copy the entire output (including BEGIN and END lines) to HOST_PRIVATE_KEY variable
```

## Server Setup for Deployment

The deployment server must be configured before the first deployment:

```bash
# 1. SSH into your server
ssh user@your-server-ip

# 2. Install requirements
sudo apt update
sudo apt install -y python3.13 python3-pip git postgresql postgresql-contrib

# 3. Install uv
pip3 install uv

# 4. Clone the repository
cd ~
git clone https://gitlab.com/YOUR_USERNAME/examen-devops.git
cd examen-devops

# 5. Configure environment
cp env.example .env
# Edit .env with your production values

# 6. Make scripts executable
chmod +x start.sh stop.sh

# 7. Set up database
sudo -u postgres createdb app_db

# 8. Test manual deployment
./start.sh
curl http://localhost:8000/health
./stop.sh
```

## Testing the Setup

See `TESTING_CHECKLIST.md` for a comprehensive guide to test:
1. ✅ Pull Request workflow (tests only)
2. ✅ Merge to main workflow (tests + deployment)
3. ✅ Application runs on production server

### Quick Test

```bash
# 1. Create a test branch
git checkout -b test-cicd
echo "# Test change" >> src/main.py
git add . && git commit -m "test: CI/CD workflow"
git push origin test-cicd

# 2. Create a Merge Request in GitLab
# Expected: Unit and Functional tests run

# 3. Merge the MR to main
# Expected: All tests run + deployment happens

# 4. Verify deployment
curl http://YOUR_SERVER_IP:8000/health
# Expected: {"status":"healthy"}
```

## Project Structure

```
examen-devops/
├── src/                    # Application source code
│   ├── routers/           # API endpoints
│   ├── models/            # Database models
│   ├── cruds/             # CRUD operations
│   ├── dependencies/      # FastAPI dependencies
│   └── main.py            # Application entry point
├── tests/                 # Test suite
│   ├── unit/              # Unit tests
│   ├── functional/        # Functional tests
│   └── interface/         # Interface tests
├── Dockerfile             # Production container
├── Dockerfile.test        # Testing container
├── docker-compose.yml     # PostgreSQL service
├── .gitlab-ci.yml         # CI/CD pipeline configuration
├── start.sh               # Start application script
├── stop.sh                # Stop application script
├── env.example            # Environment variables template
└── pyproject.toml         # Python dependencies
```

## API Endpoints

- `GET /` - Welcome message
- `GET /health` - Health check endpoint
- `POST /api/v1/auth/login` - User authentication
- `GET /api/v1/users/me` - Get current user information

Full API documentation available at `/docs` when running.

## Testing Locally

```bash
# Run all tests
pytest

# Run specific test types
pytest tests/unit         # Unit tests only
pytest tests/functional   # Functional tests only
pytest tests/interface    # Interface tests only

# Run with coverage
pytest --cov=src tests/
```

## Troubleshooting

### Tests fail in CI/CD
- Check that GitLab Runner has Docker-in-Docker capability
- Verify PostgreSQL container starts properly (check logs)

### SSH deployment fails
- Verify HOST_PRIVATE_KEY variable is set correctly (includes BEGIN/END lines)
- Check server firewall allows SSH connections
- Ensure the public key is in `~/.ssh/authorized_keys` on the server

### Application doesn't start on server
- Check `.env` file exists and has correct values
- Verify database is running and accessible
- Check logs: `ssh user@server "cd ~/examen-devops && tail -f nohup.out"`

## For the Professor

This repository is ready for evaluation:

1. ✅ Repository is **public**
2. ✅ Fork the repository
3. ✅ Configure the 7 required CI/CD variables (HOST_IP, HOST_PORT, HOST_PRIVATE_KEY, DB_HOST, DB_PORT, DB_USERNAME, DB_PASSWORD)
4. ✅ Set up a deployment server (Ubuntu with Docker and SSH access)
5. ✅ Create a PR with backend changes → tests will run
6. ✅ Merge the PR → all tests + deployment will execute
7. ✅ Application will be available at `http://<HOST_IP>:8000`

## License

This project is part of the ITBA DevOps course examination.

---

**Author:** Chris Ijjas  
**Course:** DevOps - ITBA  
**Date:** October 2025
