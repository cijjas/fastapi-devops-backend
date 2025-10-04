# Examen DevOps - Christian Ijjas (63555)

## Proceso de Resolución

Este proyecto fue todo un desafío. Inicialmente arranqué de forma bastante naive, pensando que los tests estaban bien y que iba a ser directo. Cuando nada funcionaba, me tocó frenar, releer bien el enunciado y replantear todo desde cero.

Empecé armando los Dockerfiles (`Dockerfile` y `Dockerfile.test`), que no me dieron mucho problema. Al testear localmente me di cuenta que los tests fallaban porque faltaba la conexión a la base de datos. Ver los primeros ticks verdes en GitLab después de varios rojos fue un alivio bárbaro.

La parte de build fue más directa. En el pipeline se puede ver que se imprime la URL de la imagen pusheada a ttl.sh.

El deploy con Ansible fue lo que más me costó. Al principio pensé que no tenía otra alternativa que deployar en el contenedor Ubuntu que tenía local, así que me armé un runner local con gitlab-runner, le puse tags específicos y todo. Iba a entregar así, pero me pareció poco realista asumir que se iba a probar solo localmente y poco práctico pedirles que se armen su propio runner con tags específicos.

Con un poco de tiempo extra decidí deployar en un servidor remoto (en mi caso usé una instancia EC2 en AWS). Copié la llave privada, el IP y lo necesario, hice algunos cambios en el pipeline y logré hacer el deploy con Ansible como si fuera un caso real. Al final pude hacer el curl a `http://ip-servidor:8000/health` y recibir la respuesta exitosamente.

Gran trabajo, la verdad. Difícil de resolver en 2 horas si no venís entrado en calor.

## Arquitectura del Pipeline

![Deployment Diagram](diagram.png)

### Stages

- **Test**: Ejecuta tests unitarios, funcionales y de interfaz según la rama
- **Build**: Construye y pushea la imagen Docker a ttl.sh
- **Deploy**: Deploya la aplicación en producción usando Ansible

### Arquitectura Completa del Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                         DEVELOPER                                │
│                    (Feature Development)                         │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ git push origin feature-branch
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                         GITLAB                                   │
│                    (Source Control)                              │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ Creates Merge Request
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    GITLAB CI/CD PIPELINE                         │
│                    (Pull Request Flow)                           │
│                                                                  │
│  STAGE: TEST                                                     │
│  ┌──────────────────┐  ┌──────────────────┐                    │
│  │  Unit Tests      │  │ Functional Tests │                    │
│  │  (Parallel)      │  │   (Parallel)     │                    │
│  └──────────────────┘  └──────────────────┘                    │
│           │                      │                               │
│           └──────────┬───────────┘                               │
│                      │                                           │
│                  Tests Pass ✓                                    │
│                      │                                           │
│              PR Ready to Merge                                   │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ Merge to main
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    GITLAB CI/CD PIPELINE                         │
│                      (Main Branch Flow)                          │
│                                                                  │
│  STAGE 1: TEST (Parallel Execution)                             │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐           │
│  │ Unit Tests   │ │ Functional   │ │ Interface    │           │
│  │              │ │ Tests        │ │ Tests        │           │
│  └──────────────┘ └──────────────┘ └──────────────┘           │
│           │                │                 │                  │
│           └────────────────┼─────────────────┘                  │
│                            │                                     │
│                     All Tests Pass ✓                            │
│                            │                                     │
│  ──────────────────────────────────────────────────────────     │
│                            │                                     │
│  STAGE 2: BUILD                                                 │
│  ┌──────────────────────────────────────────────┐              │
│  │  1. Build production Docker image            │              │
│  │  2. Tag: ttl.sh/backend-<commit>:1h          │              │
│  │  3. Push to ttl.sh registry                  │              │
│  │  4. Print Image URL ✓                        │              │
│  └──────────────────────────────────────────────┘              │
│                            │                                     │
│                    Image Pushed ✓                               │
│                            │                                     │
│  ──────────────────────────────────────────────────────────     │
│                            │                                     │
│  STAGE 3: DEPLOY                                                │
│  ┌──────────────────────────────────────────────┐              │
│  │  1. Install Ansible + SSH tools              │              │
│  │  2. Configure SSH with HOST_PRIVATE_KEY      │              │
│  │  3. Create Ansible inventory dynamically     │              │
│  │  4. Execute playbook.yml                     │              │
│  │  5. Pass secrets as variables                │              │
│  └──────────────────────────────────────────────┘              │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ SSH Connection
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PRODUCTION SERVER                             │
│                   (Ubuntu + Docker + SSH)                        │
│                                                                  │
│  ANSIBLE PLAYBOOK EXECUTION:                                    │
│  ┌───────────────────────────────────────────┐                 │
│  │ 1. ✓ Ensure Docker installed              │                 │
│  │ 2. ✓ Start Docker service                 │                 │
│  │ 3. ✓ Stop old backend-app container       │                 │
│  │ 4. ✓ Remove old container                 │                 │
│  │ 5. ✓ Pull ttl.sh/backend-<commit>:1h      │                 │
│  │ 6. ✓ Create /tmp/backend.env with secrets │                 │
│  │ 7. ✓ docker run --detach backend-app      │                 │
│  │      - Port: 8000:8000                     │                 │
│  │      - Restart: always                     │                 │
│  │      - Env file: /tmp/backend.env          │                 │
│  │ 8. ✓ Health check: /health endpoint       │                 │
│  │ 9. ✓ Report deployment status              │                 │
│  └───────────────────────────────────────────┘                 │
│                                                                  │
│  RUNNING CONTAINER:                                             │
│  ┌──────────────────────────────────────────┐                  │
│  │  Container: backend-app                  │                  │
│  │  Image: ttl.sh/backend-xxx:1h            │                  │
│  │  Port: 0.0.0.0:8000 → 8000              │                  │
│  │  Status: Running                         │                  │
│  │  Restart: always                         │                  │
│  └──────────────────────────────────────────┘                  │
│                            │                                     │
│                            │ Connects to                         │
│                            ▼                                     │
│  ┌──────────────────────────────────────────┐                  │
│  │       PostgreSQL Database                │                  │
│  │       (Configured via secrets)           │                  │
│  └──────────────────────────────────────────┘                  │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ HTTP Requests
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                         END USERS                                │
│              http://<HOST_IP>:8000                               │
│              http://<HOST_IP>:8000/docs                          │
│              http://<HOST_IP>:8000/health                        │
└─────────────────────────────────────────────────────────────────┘
```

### Stage: Test

Se utiliza un template base (`.test_template`) que:

- Construye la imagen de test desde `Dockerfile.test`
- Levanta una red Docker aislada (`test-network`)
- Corre un contenedor PostgreSQL con credenciales de test
- Ejecuta los tests correspondientes con pytest
- Limpia todos los recursos al finalizar

**Para Merge Requests**: Solo ejecuta tests unitarios y funcionales.
**Para la rama main**: Ejecuta todos los tests (unitarios, funcionales y de interfaz).

### Stage: Build

Solo se ejecuta en la rama main después de que todos los tests pasen:

- Construye la imagen de producción desde `Dockerfile`
- La pushea a ttl.sh con un tag único basado en el commit SHA
- Imprime la URL de la imagen para trazabilidad

**Variables importantes:**
```yaml
TTL_IMAGE: ttl.sh/backend-$CI_COMMIT_SHORT_SHA:1h
```

### Stage: Deploy

Deploya la aplicación en un servidor remoto usando Ansible:

#### Preparación

- Instala `openssh-client` y `ansible`
- Configura la clave SSH privada desde variables CI/CD
- Genera dinámicamente el `inventory.ini` con los datos del host

#### Ejecución

- Verifica la conexión SSH al servidor
- Ejecuta el playbook de Ansible pasando variables de entorno (imagen Docker, credenciales de BD, etc.)
- Imprime la URL final de la aplicación

#### Variables CI/CD requeridas

- `HOST_PRIVATE_KEY`: Clave privada SSH para acceder al servidor
- `HOST_IP`: IP del servidor de producción
- `HOST_PORT`: Puerto SSH (por defecto 22)
- `DB_HOST`, `DB_PORT`, `DB_USERNAME`, `DB_PASSWORD`: Credenciales de la base de datos

## Requisitos del Servidor de Producción

El servidor de producción (cualquier servidor Ubuntu/Debian con acceso SSH) debe tener:

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Docker
sudo apt install -y docker.io

# Iniciar y habilitar Docker
sudo systemctl start docker
sudo systemctl enable docker

# Agregar usuario al grupo docker
sudo usermod -aG docker <usuario>

# Verificar instalación
docker --version
docker ps

# Salir y volver a entrar para aplicar cambios de grupo
exit
```

El playbook de Ansible verifica estos requisitos antes de deployar.

## Verificación

Una vez completado el deploy, la aplicación está disponible en:
```
http://<HOST_IP>:8000
```

**Endpoint de health check:**
```bash
curl http://<HOST_IP>:8000/health
```