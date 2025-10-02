# Quick Reference - DevOps Backend

## 🎯 Comandos Esenciales

### Setup Inicial
```bash
# Instalar uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Instalar dependencias
uv pip install -e .

# Crear archivo .env
cp env.example .env

# Iniciar PostgreSQL
docker-compose up -d
```

### Desarrollo
```bash
# Ejecutar aplicación
uvicorn src.main:app --reload

# Ver logs de PostgreSQL
docker-compose logs -f postgres

# Detener servicios
docker-compose down
```

### Testing
```bash
# Todos los tests
pytest

# Tests con coverage
pytest --cov=src --cov-report=html

# Tests específicos
pytest tests/unit           # Solo unitarios
pytest tests/functional     # Solo funcionales
pytest tests/interface      # Solo interface

# Test específico
pytest tests/unit/test_u_users.py -v
```

### Docker
```bash
# Build imagen de producción
docker build -t backend:prod .

# Build imagen de testing
docker build -f Dockerfile.test -t backend:test .

# Ejecutar contenedor de producción
docker run -p 8000:8000 --env-file .env backend:prod

# Ejecutar tests en contenedor
docker run --rm --network host \
  -e DATABASE_HOST=localhost \
  -e DATABASE_USER=postgres \
  -e DATABASE_PASSWORD=postgres \
  -e DATABASE_NAME=app_db \
  -e SECRET_KEY=test-key \
  backend:test pytest tests/unit -v
```

### Git & GitLab
```bash
# Crear nueva rama
git checkout -b feature/mi-feature

# Commits
git add .
git commit -m "descripción del cambio"

# Push y crear MR
git push origin feature/mi-feature
# Luego crear MR en GitLab UI

# Merge a main (después de aprobación)
git checkout main
git pull origin main
```

## 📊 Pipeline de GitLab CI/CD

### Stages
1. **test**: Ejecuta tests (unit, functional, interface)
2. **deploy**: Despliega a ttl.sh

### Jobs en Merge Request
- `test:unit:mr`: Tests unitarios
- `test:functional:mr`: Tests funcionales

### Jobs en Main
- `test:unit:main`: Tests unitarios
- `test:functional:main`: Tests funcionales
- `test:interface:main`: Tests de interfaz
- `deploy:ttl`: Deploy a ttl.sh (solo si todos los tests pasan)

### Verificar Pipeline
```bash
# Ver pipelines
# GitLab UI → CI/CD → Pipelines

# Logs de un job específico
# Click en el job → Ver logs
```

## 🔍 Endpoints de la API

### Public
- `GET /`: Welcome message
- `GET /health`: Health check

### Auth
- `POST /api/v1/auth/login`: Login de usuario
- `POST /api/v1/auth/refresh`: Refresh token

### Users
- `GET /api/v1/users/me`: Usuario actual (requiere auth)
- `GET /api/v1/users`: Listar usuarios (requiere admin)
- `POST /api/v1/users`: Crear usuario (requiere admin)

### Documentación
- `GET /docs`: Swagger UI
- `GET /redoc`: ReDoc

## 🔧 Troubleshooting

### Problema: Tests fallan con error de conexión a DB
```bash
# Verificar que PostgreSQL está corriendo
docker-compose ps

# Reiniciar PostgreSQL
docker-compose restart postgres

# Ver logs
docker-compose logs postgres
```

### Problema: "Module not found"
```bash
# Reinstalar dependencias
uv pip install -e .

# Verificar PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
```

### Problema: Puerto 8000 ya en uso
```bash
# Encontrar proceso usando el puerto
lsof -ti:8000

# Matar proceso
kill -9 $(lsof -ti:8000)

# O usar otro puerto
uvicorn src.main:app --reload --port 8001
```

### Problema: Pipeline de GitLab falla
```bash
# 1. Ejecutar tests localmente primero
pytest -v

# 2. Verificar sintaxis de .gitlab-ci.yml
# Usar GitLab CI Lint: GitLab UI → CI/CD → Editor

# 3. Revisar logs del job fallido en GitLab
# GitLab UI → CI/CD → Pipelines → Click en job fallido
```

### Problema: Deploy a ttl.sh falla
```bash
# Verificar que la imagen se construye localmente
docker build -f Dockerfile -t test:latest .

# Push manual a ttl.sh para probar
docker tag test:latest ttl.sh/test-manual:1h
docker push ttl.sh/test-manual:1h
```

## 🌐 Variables de Entorno

### Requeridas
```bash
SECRET_KEY=tu-clave-secreta-aqui
DATABASE_HOST=localhost
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
DATABASE_NAME=app_db
```

### Opcionales
```bash
LOG_LEVEL=DEBUG
PORT=8000
HOST=0.0.0.0
```

## 📦 Estructura de Directorios

```
backend/
├── src/
│   ├── cruds/          # Operaciones de base de datos
│   ├── database/       # Configuración de DB
│   ├── dependencies/   # Dependencies de FastAPI
│   ├── models/         # Modelos SQLModel
│   ├── routers/        # Endpoints de API
│   ├── settings/       # Configuración
│   └── main.py         # App principal
├── tests/
│   ├── unit/           # Tests unitarios
│   ├── functional/     # Tests funcionales
│   └── interface/      # Tests de interfaz
├── Dockerfile          # Imagen de producción
├── Dockerfile.test     # Imagen de testing
└── .gitlab-ci.yml      # Pipeline CI/CD
```

## 🔐 Credenciales por Defecto

### Admin User
```
Username: admin
Email: admin@example.com
Password: admin
```

### Database
```
User: postgres
Password: postgres
Database: app_db
```

⚠️ **IMPORTANTE**: Cambiar estas credenciales en producción!

## 📝 Checklist Pre-Push

- [ ] Tests pasan localmente (`pytest`)
- [ ] Código formateado (`ruff format .`)
- [ ] Sin errores de linting (`ruff check .`)
- [ ] Archivo .env no está en git
- [ ] Commit message es descriptivo
- [ ] Branch actualizada con main (`git pull origin main`)

## 📚 Recursos Adicionales

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLModel Docs](https://sqlmodel.tiangolo.com/)
- [GitLab CI/CD Docs](https://docs.gitlab.com/ee/ci/)
- [Docker Docs](https://docs.docker.com/)
- [ttl.sh](https://ttl.sh/) - Ephemeral Docker Registry

