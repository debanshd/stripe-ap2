# Google Cloud Deployment Plan for AP2 + Stripe Integration

This deployment plan covers the complete deployment of both the FastAPI backend and minimalistic frontend to Google Cloud Platform.

## **Overview**

The deployment strategy uses Google Cloud Run for serverless deployment, which provides:
- **Automatic scaling** based on traffic
- **Pay-per-use** pricing model
- **Built-in HTTPS** and global load balancing
- **Easy CI/CD** with Cloud Build
- **Secure secret management** with Secret Manager

## **Architecture Overview**

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API    │    │   External      │
│   (Static)      │◄──►│   (Cloud Run)    │◄──►│   Services      │
│   (Cloud Run)   │    │                  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   CDN/Static    │    │   Secret Manager │    │   Stripe API    │
│   Assets        │    │   (API Keys)     │    │   (Payments)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## **Phase 1: Google Cloud Setup**

### **1.1 Prerequisites**

```bash
# Install Google Cloud CLI
# macOS: brew install google-cloud-sdk
# Or download from: https://cloud.google.com/sdk/docs/install

# Authenticate and set up project
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
gcloud services enable secretmanager.googleapis.com
gcloud services enable storage.googleapis.com
```

### **1.2 Project Configuration**

```bash
# Set environment variables
export PROJECT_ID="your-project-id"
export REGION="us-central1"
export SERVICE_NAME="stripe-ap2-api"
export FRONTEND_SERVICE_NAME="stripe-ap2-frontend"

# Verify project setup
gcloud config get-value project
gcloud config get-value compute/region
```

## **Phase 2: Backend Deployment**

### **2.1 Update Dependencies for Production**

Update `pyproject.toml` with production dependencies:

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "stripe-ap2"
version = "0.1.0"
description = "AP2 Protocol + Stripe Integration for Agent-to-Agent E-commerce"
authors = [{name = "Your Name", email = "your.email@example.com"}]
license = "MIT"
readme = "README.md"
requires-python = ">=3.9"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "pydantic>=2.5.0",
    "stripe>=7.0.0",
    "python-dotenv>=1.0.0",
    "httpx>=0.25.0",
    "google-cloud-secret-manager>=2.16.0",
    "google-cloud-logging>=3.8.0",
    "structlog>=23.2.0",
    "git+https://github.com/google-agentic-commerce/AP2.git@main"
]

[project.optional-dependencies]
dev = [
    "black>=23.0.0",
    "isort>=5.12.0"
]
nlp = [
    "openai>=1.0.0",
    "anthropic>=0.7.0",
    "langchain>=0.1.0"
]
```

### **2.2 Create Production Dockerfile**

Create `Dockerfile` in the project root:

```dockerfile
# Multi-stage build for production
FROM python:3.11-slim as builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files
COPY pyproject.toml .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -e .

# Production stage
FROM python:3.11-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY src/ ./src/
COPY static/ ./static/
COPY scripts/ ./scripts/

# Create non-root user
RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app
USER app

# Set environment variables
ENV PORT=8080
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Expose port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8080/health || exit 1

# Run the application
CMD ["uvicorn", "src.merchant_agent.main:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "1"]
```

### **2.3 Update Backend for Production**

Update `src/merchant_agent/main.py` for production deployment:

```python
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
from pathlib import Path
from google.cloud import secretmanager
import logging

from .routers import router
from .services import StripeService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_secret(secret_name: str) -> str:
    """Retrieve secret from Google Secret Manager."""
    try:
        client = secretmanager.SecretManagerServiceClient()
        project_id = os.getenv("GOOGLE_CLOUD_PROJECT")
        name = f"projects/{project_id}/secrets/{secret_name}/versions/latest"
        response = client.access_secret_version(request={"name": name})
        return response.payload.data.decode("UTF-8")
    except Exception as e:
        logger.warning(f"Failed to retrieve secret {secret_name}: {e}")
        # Fallback to environment variable
        return os.getenv(secret_name.upper().replace("-", "_"))

app = FastAPI(
    title="AP2 + Stripe Merchant Agent",
    description="Agent-to-Agent E-commerce with Stripe Integration",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
static_dir = Path(__file__).parent.parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Dependency injection with secret management
def get_stripe_service() -> StripeService:
    stripe_key = get_secret("stripe-secret-key")
    if not stripe_key:
        raise HTTPException(status_code=500, detail="Stripe secret key not found")
    return StripeService(api_key=stripe_key)

# Include routers
app.include_router(router, prefix="/api/v1", dependencies=[Depends(get_stripe_service)])

# Serve the main page
@app.get("/")
async def read_index():
    """Serve the main shopping page."""
    static_dir = Path(__file__).parent.parent.parent / "static"
    index_file = static_dir / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "AP2 + Stripe Merchant Agent API", "version": "0.1.0"}

@app.get("/health")
async def health_check():
    """Health check endpoint for Cloud Run."""
    return {"status": "healthy", "service": "stripe-ap2-api"}

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting AP2 + Stripe Merchant Agent API")
    logger.info(f"Environment: {os.getenv('ENVIRONMENT', 'development')}")
```

### **2.4 Create Cloud Build Configuration**

Create `cloudbuild.yaml`:

```yaml
# cloudbuild.yaml
steps:
  # Build the container image
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/stripe-ap2:$COMMIT_SHA', '.']
  
  # Push the container image to Container Registry
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/stripe-ap2:$COMMIT_SHA']
  
  # Deploy container image to Cloud Run
  - name: 'gcr.io/google.com/cloudsdktool/cloud-sdk'
    entrypoint: gcloud
    args:
      - 'run'
      - 'deploy'
      - 'stripe-ap2-api'
      - '--image'
      - 'gcr.io/$PROJECT_ID/stripe-ap2:$COMMIT_SHA'
      - '--region'
      - 'us-central1'
      - '--platform'
      - 'managed'
      - '--allow-unauthenticated'
      - '--memory'
      - '1Gi'
      - '--cpu'
      - '1'
      - '--min-instances'
      - '0'
      - '--max-instances'
      - '10'
      - '--set-env-vars'
      - 'GOOGLE_CLOUD_PROJECT=$PROJECT_ID,ENVIRONMENT=production'
      - '--set-secrets'
      - 'STRIPE_SECRET_KEY=stripe-secret-key:latest,STRIPE_WEBHOOK_SECRET=stripe-webhook-secret:latest,OPENAI_API_KEY=openai-api-key:latest,ANTHROPIC_API_KEY=anthropic-api-key:latest'

# Store images in Container Registry
images:
  - 'gcr.io/$PROJECT_ID/stripe-ap2:$COMMIT_SHA'
```

### **2.5 Secret Management Setup**

```bash
# Create secrets in Google Secret Manager
echo "sk_test_your_stripe_secret_key" | gcloud secrets create stripe-secret-key --data-file=-
echo "whsec_your_webhook_secret" | gcloud secrets create stripe-webhook-secret --data-file=-
echo "sk-your_openai_api_key" | gcloud secrets create openai-api-key --data-file=-
echo "sk-ant-your_anthropic_api_key" | gcloud secrets create anthropic-api-key --data-file=-

# Get the service account email for Cloud Run
SERVICE_ACCOUNT_EMAIL=$(gcloud iam service-accounts list --filter="displayName:Compute Engine default service account" --format="value(email)")

# Grant Cloud Run service account access to secrets
gcloud secrets add-iam-policy-binding stripe-secret-key \
    --member="serviceAccount:${SERVICE_ACCOUNT_EMAIL}" \
    --role="roles/secretmanager.secretAccessor"

gcloud secrets add-iam-policy-binding stripe-webhook-secret \
    --member="serviceAccount:${SERVICE_ACCOUNT_EMAIL}" \
    --role="roles/secretmanager.secretAccessor"

gcloud secrets add-iam-policy-binding openai-api-key \
    --member="serviceAccount:${SERVICE_ACCOUNT_EMAIL}" \
    --role="roles/secretmanager.secretAccessor"

gcloud secrets add-iam-policy-binding anthropic-api-key \
    --member="serviceAccount:${SERVICE_ACCOUNT_EMAIL}" \
    --role="roles/secretmanager.secretAccessor"
```

### **2.6 Deploy Backend**

```bash
# Deploy using Cloud Build
gcloud builds submit --config cloudbuild.yaml .

# Or deploy directly (alternative method)
gcloud run deploy stripe-ap2-api \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --memory 1Gi \
    --cpu 1 \
    --min-instances 0 \
    --max-instances 10 \
    --set-env-vars GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project),ENVIRONMENT=production \
    --set-secrets STRIPE_SECRET_KEY=stripe-secret-key:latest,STRIPE_WEBHOOK_SECRET=stripe-webhook-secret:latest
```

## **Phase 3: Frontend Deployment**

### **3.1 Update Frontend for Production**

Update `static/app.js` to use production API URL:

```javascript
// AP2 Shopping Agent - Frontend Implementation
class ShoppingAgent {
    constructor() {
        // Use production API URL or fallback to current origin
        this.apiBaseUrl = window.location.origin + '/api/v1';
        this.currentProducts = [];
        this.initializeEventListeners();
        this.loadDefaultProducts();
    }

    // ... rest of the implementation remains the same
}

// Initialize the shopping agent when the page loads
let shoppingAgent;
document.addEventListener('DOMContentLoaded', () => {
    shoppingAgent = new ShoppingAgent();
});
```

### **3.2 Frontend Deployment Options**

#### **Option A: Deploy with Backend (Recommended)**

The frontend is already included in the backend deployment and will be served at the root URL.

#### **Option B: Separate Frontend Service**

If you want to deploy the frontend separately:

```bash
# Create a separate frontend service
gcloud run deploy stripe-ap2-frontend \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --memory 512Mi \
    --cpu 1 \
    --min-instances 0 \
    --max-instances 5 \
    --set-env-vars API_BASE_URL=https://stripe-ap2-api-xxxxx-uc.a.run.app
```

## **Phase 4: Domain and SSL Configuration**

### **4.1 Custom Domain Setup (Optional)**

```bash
# Map custom domain to Cloud Run service
gcloud run domain-mappings create \
    --service stripe-ap2-api \
    --domain api.yourdomain.com \
    --region us-central1

# For frontend (if deployed separately)
gcloud run domain-mappings create \
    --service stripe-ap2-frontend \
    --domain yourdomain.com \
    --region us-central1
```

### **4.2 SSL Certificate**

Cloud Run automatically provides SSL certificates for custom domains. No additional configuration needed.

## **Phase 5: Monitoring and Logging**

### **5.1 Cloud Logging Setup**

```bash
# View logs
gcloud logs read "resource.type=cloud_run_revision AND resource.labels.service_name=stripe-ap2-api" --limit 50

# Stream logs in real-time
gcloud logs tail "resource.type=cloud_run_revision AND resource.labels.service_name=stripe-ap2-api"
```

### **5.2 Monitoring Dashboard**

1. Navigate to [Google Cloud Console](https://console.cloud.google.com/run)
2. Select your service
3. View metrics, logs, and performance data
4. Set up alerts for errors and performance issues

### **5.3 Error Monitoring**

Add error tracking to your FastAPI app:

```python
# Add to src/merchant_agent/main.py
import logging
from google.cloud import logging as cloud_logging

# Configure Cloud Logging
client = cloud_logging.Client()
client.setup_logging()

logger = logging.getLogger(__name__)

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception: {exc}", exc_info=True)
    return {"error": "Internal server error", "detail": str(exc)}
```

## **Phase 6: CI/CD Pipeline**

### **6.1 GitHub Actions (Optional)**

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Google Cloud Run

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Setup Google Cloud CLI
      uses: google-github-actions/setup-gcloud@v0
      with:
        service_account_key: ${{ secrets.GCP_SA_KEY }}
        project_id: ${{ secrets.GCP_PROJECT_ID }}
    
    - name: Configure Docker
      run: gcloud auth configure-docker
    
    - name: Deploy to Cloud Run
      run: |
        gcloud builds submit --config cloudbuild.yaml .
```

### **6.2 Manual Deployment Commands**

```bash
# Quick deployment script
#!/bin/bash
set -e

echo "🚀 Deploying AP2 + Stripe Integration to Google Cloud Run..."

# Build and deploy
gcloud builds submit --config cloudbuild.yaml .

# Get the service URL
SERVICE_URL=$(gcloud run services describe stripe-ap2-api --region=us-central1 --format="value(status.url)")

echo "✅ Deployment complete!"
echo "🌐 Service URL: $SERVICE_URL"
echo "📊 View logs: gcloud logs tail 'resource.type=cloud_run_revision AND resource.labels.service_name=stripe-ap2-api'"
```

## **Phase 7: Testing and Validation**

### **7.1 Health Check**

```bash
# Test the deployed service
curl https://your-service-url.run.app/health

# Expected response:
# {"status": "healthy", "service": "stripe-ap2-api"}
```

### **7.2 API Testing**

```bash
# Test product search
curl -X POST https://your-service-url.run.app/api/v1/merchant \
  -H "Content-Type: application/json" \
  -d '{
    "message_type": "ProductSearchRequest",
    "message_id": "test_search",
    "timestamp": "2024-01-01T00:00:00Z",
    "data": {"query": "shirt", "max_price_cents": null, "filters": {}}
  }'
```

### **7.3 Frontend Testing**

1. Visit your deployed URL
2. Test the search functionality
3. Test the purchase flow (use Stripe test cards)
4. Verify webhook handling

## **Phase 8: Production Optimization**

### **8.1 Performance Tuning**

```yaml
# Update cloudbuild.yaml for production
- '--memory'
- '2Gi'
- '--cpu'
- '2'
- '--min-instances'
- '1'
- '--max-instances'
- '100'
- '--concurrency'
- '1000'
```

### **8.2 Security Hardening**

```python
# Update CORS settings in main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific domains only
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### **8.3 Cost Optimization**

- Set appropriate min/max instances
- Use appropriate memory and CPU allocation
- Monitor usage and adjust resources as needed

## **Deployment Checklist**

- [ ] Google Cloud project created and APIs enabled
- [ ] Secrets created in Secret Manager
- [ ] Dockerfile created and tested locally
- [ ] Cloud Build configuration created
- [ ] Backend deployed to Cloud Run
- [ ] Frontend accessible at root URL
- [ ] Health checks passing
- [ ] API endpoints responding correctly
- [ ] Stripe integration working
- [ ] Webhooks configured and working
- [ ] Monitoring and logging set up
- [ ] Custom domain configured (optional)
- [ ] SSL certificate active
- [ ] Performance testing completed
- [ ] Security review completed

## **Troubleshooting**

### **Common Issues**

1. **Secret Access Denied**: Ensure service account has `secretmanager.secretAccessor` role
2. **Build Failures**: Check Dockerfile syntax and dependency versions
3. **Service Not Starting**: Check logs for startup errors
4. **CORS Issues**: Verify CORS configuration matches your frontend domain
5. **Stripe Webhook Failures**: Ensure webhook URL is accessible and secret is correct

### **Useful Commands**

```bash
# View service details
gcloud run services describe stripe-ap2-api --region=us-central1

# View service logs
gcloud logs read "resource.type=cloud_run_revision AND resource.labels.service_name=stripe-ap2-api" --limit 100

# Update service
gcloud run services update stripe-ap2-api --region=us-central1 --memory=2Gi

# Delete service
gcloud run services delete stripe-ap2-api --region=us-central1
```

This deployment plan provides a complete, production-ready setup for your AP2 + Stripe integration on Google Cloud Platform.
