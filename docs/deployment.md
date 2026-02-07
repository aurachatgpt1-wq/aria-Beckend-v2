# Deployment Guide

## Docker Deployment (Recommended)

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- Ollama running (local or cloud)

### Quick Start

1. **Clone and configure**:
```bash
git clone <repository-url>
cd aria-backend
cp .env.example .env
# Edit .env with production values
```

2. **Build and start**:
```bash
docker-compose build
docker-compose up -d
```

3. **Verify deployment**:
```bash
curl http://localhost:8000/health
```

4. **Ingest documents**:
```bash
# Copy PDFs to data/uploads/
docker exec -it aria_backend python scripts/ingest_documents.py
```

### Production Configuration

#### docker-compose.yml

```yaml
version: '3.8'

services:
  aria-backend:
    build: .
    container_name: aria_backend
    restart: always
    env_file:
      - .env
    ports:
      - "8000:8000"
    volumes:
      - ./data/chroma_db:/app/data/chroma_db
      - ./data/uploads:/app/data/uploads
      - ./data/logs:/app/data/logs
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    extra_hosts:
      - "host.docker.internal:host-gateway"
```

#### Environment Variables

Production `.env`:
```bash
OLLAMA_HOST=http://host.docker.internal:11434
OLLAMA_MODEL=gpt-oss:20b-cloud
OLLAMA_EMBEDDING_MODEL=mxbai-embed-large
OLLAMA_CLOUD_API_KEY=<your-api-key>

CHUNK_SIZE=500
CHUNK_OVERLAP=200
RETRIEVAL_K=5
TEMPERATURE=0.4

CHROMA_DB_PATH=./data/chroma_db
UPLOAD_DIR=./data/uploads
```

## Local Production Deployment

### Using Uvicorn

```bash
# Install production dependencies
pip install -r requirements/base.txt

# Run with multiple workers
uvicorn aria.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --log-level info
```

### Using Gunicorn + Uvicorn Workers

```bash
# Install gunicorn
pip install gunicorn

# Run with gunicorn
gunicorn aria.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile -
```

## Cloud Deployment

### AWS (EC2)

1. **Launch EC2 instance** (Ubuntu 22.04, t3.medium+)

2. **Install dependencies**:
```bash
sudo apt update
sudo apt install -y docker.io docker-compose git
sudo systemctl enable docker
sudo systemctl start docker
```

3. **Deploy application**:
```bash
git clone <repository-url>
cd aria-backend
sudo docker-compose up -d
```

4. **Setup reverse proxy** (Nginx):
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### GCP (Cloud Run)

```bash
# Build container
gcloud builds submit --tag gcr.io/PROJECT_ID/aria-backend

# Deploy
gcloud run deploy aria-backend \
  --image gcr.io/PROJECT_ID/aria-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars OLLAMA_HOST=https://your-ollama-endpoint
```

### Azure (Container Instances)

```bash
# Create resource group
az group create --name aria-backend-rg --location eastus

# Build and push image
az acr build --registry myregistry \
  --image aria-backend:latest .

# Deploy
az container create \
  --resource-group aria-backend-rg \
  --name aria-backend \
  --image myregistry.azurecr.io/aria-backend:latest \
  --dns-name-label aria-backend \
  --ports 8000 \
  --environment-variables OLLAMA_HOST=<ollama-endpoint>
```

## Kubernetes Deployment

### Deployment YAML

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: aria-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: aria-backend
  template:
    metadata:
      labels:
        app: aria-backend
    spec:
      containers:
      - name: aria-backend
        image: aria-backend:0.0.1
        ports:
        - containerPort: 8000
        env:
        - name: OLLAMA_HOST
          value: "http://ollama-service:11434"
        volumeMounts:
        - name: chroma-db
          mountPath: /app/data/chroma_db
      volumes:
      - name: chroma-db
        persistentVolumeClaim:
          claimName: chroma-db-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: aria-backend-service
spec:
  selector:
    app: aria-backend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

## Monitoring

### Health Checks

```bash
# HTTP health check
curl http://localhost:8000/health

# Docker health check
docker inspect --format='{{.State.Health.Status}}' aria_backend
```

### Logs

```bash
# Docker logs
docker-compose logs -f

# Application logs
tail -f data/logs/aria-backend.log
```

### Metrics (Optional)

Add Prometheus monitoring:

```python
# src/aria/main.py
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()
Instrumentator().instrument(app).expose(app)
```

## Backup & Recovery

### Vector Database Backup

```bash
# Backup ChromaDB
tar -czf chroma-backup-$(date +%Y%m%d).tar.gz data/chroma_db/

# Restore
tar -xzf chroma-backup-YYYYMMDD.tar.gz
```

### Automated Backups

Cron job:
```bash
0 2 * * * cd /path/to/aria-backend && tar -czf backups/chroma-$(date +\%Y\%m\%d).tar.gz data/chroma_db/
```

## Performance Tuning

### Uvicorn Workers

```bash
# CPU-intensive: workers = (CPU cores * 2) + 1
uvicorn aria.main:app --workers 9  # For 4-core machine
```

### Database Optimization

- Enable ChromaDB WAL mode
- Use SSD for vector database
- Increase `RETRIEVAL_FETCH_K` for better accuracy (slower)

### Caching

Consider adding Redis for:
- Embedding cache
- Response cache for common queries

## Security

### HTTPS/TLS

Use reverse proxy (Nginx, Traefik) for TLS termination.

### API Authentication

Add API key authentication:
```python
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Security(api_key_header)):
    if api_key != settings.API_KEY:
        raise HTTPException(status_code=403)
```

### Firewall Rules

- Expose only port 80/443
- Restrict Ollama access to internal network
- Use security groups/firewall rules

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs aria-backend

# Check configuration
docker-compose config

# Rebuild without cache
docker-compose build --no-cache
```

### Out of Memory

- Increase Docker memory limit
- Reduce `RETRIEVAL_FETCH_K`
- Use smaller embedding model
- Add swap space

### Slow Response Times

- Check Ollama endpoint latency
- Reduce `RETRIEVAL_K`
- Add request caching
- Scale horizontally
