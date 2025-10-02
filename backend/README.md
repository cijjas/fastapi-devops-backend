# FastAPI Application

A FastAPI application using uv as package manager with complete CI/CD pipeline for GitLab.

## Features

- FastAPI backend with PostgreSQL database
- User authentication with JWT tokens
- Admin user management
- Health check endpoints
- Comprehensive test suite (unit, functional, and interface tests)
- Docker support for production and testing
- GitLab CI/CD pipeline with automated testing and deployment

## Setup

### Local Development

1. Make sure you have Python 3.13+ installed
2. Install uv if you haven't already:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
3. Copy the environment file and configure it:
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```
4. Install dependencies:
   ```bash
   uv pip install -e .
   ```
5. Start the PostgreSQL database:
   ```bash
   docker-compose up -d
   ```
6. Run the application:
   ```bash
   uvicorn src.main:app --reload
   ```

The application will be available at http://localhost:8000

### Docker

#### Production Container
```bash
docker build -t backend:latest .
docker run -p 8000:8000 --env-file .env backend:latest
```

#### Testing Container
```bash
docker build -f Dockerfile.test -t backend:test .
docker run --env-file .env backend:test
```

## Testing

### Run All Tests
```bash
pytest
```

### Run Specific Test Types
```bash
# Unit tests
pytest tests/unit

# Functional tests
pytest tests/functional

# Interface tests
pytest tests/interface
```

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints

- `GET /`: Welcome message
- `GET /health`: Health check endpoint
- `POST /api/v1/auth/login`: User authentication
- `GET /api/v1/users/me`: Get current user information

## GitLab CI/CD Pipeline

The repository includes a complete GitLab CI/CD pipeline that:

### For Pull Requests (Merge Requests)
- **Unit Tests**: Runs all unit tests in the testing container
- **Functional Tests**: Runs all functional tests in the testing container

Both test jobs run in parallel using separate steps.

### For Main Branch (after merge)
- **Unit Tests**: Runs all unit tests
- **Functional Tests**: Runs all functional tests
- **Interface Tests**: Runs all interface tests

All three test types run separately in parallel.

### Deployment
- **Deploy to ttl.sh**: Only runs if all tests pass on the main branch
- The production Docker image is built and pushed to ttl.sh
- Image is available for 1 hour at: `ttl.sh/backend-{commit-sha}:1h`

### Pipeline Stages
1. **test**: Run all test suites
2. **deploy**: Deploy to ttl.sh (only on main branch after tests pass)

### Environment Variables Required
Configure these in your GitLab CI/CD settings:
- `DATABASE_USER`: PostgreSQL username (default: postgres)
- `DATABASE_PASSWORD`: PostgreSQL password (default: postgres)
- `DATABASE_NAME`: Database name (default: app_db)
- `SECRET_KEY`: Secret key for JWT token generation

## Project Structure

```
backend/
├── src/
│   ├── cruds/          # CRUD operations
│   ├── database/       # Database configuration
│   ├── dependencies/   # FastAPI dependencies
│   ├── models/         # SQLModel models
│   ├── routers/        # API routes
│   ├── settings/       # Configuration
│   └── main.py         # Application entry point
├── tests/
│   ├── unit/           # Unit tests
│   ├── functional/     # Functional tests
│   └── interface/      # Interface tests
├── Dockerfile          # Production container
├── Dockerfile.test     # Testing container
├── .gitlab-ci.yml      # CI/CD pipeline configuration
├── docker-compose.yml  # PostgreSQL service
└── pyproject.toml      # Python dependencies
```

## Contributing

1. Create a feature branch from `main`
2. Make your changes
3. Push your branch and create a merge request
4. The CI/CD pipeline will automatically run unit and functional tests
5. After review and merge, all tests (including interface) will run
6. If all tests pass, the image will be automatically deployed to ttl.sh

## License

This project is part of the ITBA DevOps course.
