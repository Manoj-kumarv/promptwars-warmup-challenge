# 🍳 CookingPlanner

A production-ready full-stack meal planning web app. Plan breakfast, lunch, and dinner — get an automatic grocery list with cost estimates, ingredient substitutions, and a budget feasibility check. No AI/LLM used — all logic is rule-based.

---

## Architecture

```
┌──────────────────────────────────────────────────────────┐
│                     USER'S BROWSER                       │
│              React 18 + TypeScript (SPA)                 │
└────────────────────────┬─────────────────────────────────┘
                         │ HTTPS (Cloud Run managed TLS)
                         ▼
┌──────────────────────────────────────────────────────────┐
│            CLOUD RUN — cooking-planner-frontend          │
│              nginx:alpine serves /dist (SPA)             │
└────────────────────────┬─────────────────────────────────┘
                         │ REST / JSON (HTTPS)
                         ▼
┌──────────────────────────────────────────────────────────┐
│            CLOUD RUN — cooking-planner-backend           │
│         FastAPI (Python 3.12) + Uvicorn workers          │
│    ┌─────────────────────────────────────────────────┐   │
│    │  routers/  │  services/  │  models/  │  core/   │   │
│    └─────────────────────────────────────────────────┘   │
└────────────┬───────────────────────────┬─────────────────┘
             │ Cloud SQL Auth Proxy       │ Secret Manager API
             ▼                           ▼
┌────────────────────┐    ┌─────────────────────────────┐
│  Cloud SQL         │    │  GCP Secret Manager         │
│  PostgreSQL 15     │    │  - SECRET_KEY               │
│  (private VPC)     │    │  - DATABASE_URL             │
└────────────────────┘    └─────────────────────────────┘

Supporting services:
  - Cloud Logging   (structured JSON logs from all services)
  - Cloud Audit Logs (IAM and Secret access)
  - Container Registry (Docker images)
```

---

## GCP Services Used

| Service | Purpose |
|---|---|
| Cloud Run | Serverless hosting for frontend and backend containers |
| Cloud SQL (PostgreSQL 15) | Managed relational database |
| Secret Manager | Secure storage for `SECRET_KEY` and `DATABASE_URL` |
| Container Registry | Docker image storage |
| Cloud Logging | Centralised structured log aggregation |
| Cloud Audit Logs | Tracks IAM and secret access |

---

## Security Decisions

| Decision | Rationale |
|---|---|
| JWT (HS256, 24h expiry) | Stateless, no session store needed; short TTL limits exposure |
| bcrypt password hashing | Industry standard, resistant to GPU brute-force |
| Secrets in Secret Manager | No secrets in code, env files, or container images |
| Non-root container user | Limits blast radius if container is compromised |
| CORS allowlist | Explicit per-origin allowlist; no wildcard in production |
| Input validation via Pydantic | All request bodies validated at schema layer |
| HTTPS enforced by Cloud Run | TLS termination handled by GCP; no plaintext traffic |
| Read-only service account | SA has only `cloudsql.client`, `secretmanager.secretAccessor`, `logging.logWriter` |

---

## Repository Structure

```
.
├── backend/
│   ├── app/
│   │   ├── core/          # config, database, security, logging
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── routers/       # FastAPI route handlers
│   │   ├── schemas/       # Pydantic request/response models
│   │   ├── services/      # business logic (auth, meal plan, grocery engine)
│   │   ├── dependencies.py
│   │   └── main.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/    # Navbar, Alert, Spinner, ProtectedRoute
│   │   ├── context/       # AuthContext
│   │   ├── lib/           # api.ts (API abstraction layer)
│   │   ├── pages/         # Login, Signup, Dashboard, MealPlan, Grocery
│   │   ├── styles/        # global.css (mobile-first, no design library)
│   │   ├── types/         # TypeScript interfaces
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── nginx.conf
│   ├── Dockerfile
│   ├── package.json
│   └── .env.example
├── deploy/
│   ├── setup-gcp.sh       # One-time GCP project setup
│   ├── setup-secrets.sh   # Create Secret Manager secrets
│   ├── deploy-backend.sh  # Build + push + deploy backend
│   └── deploy-frontend.sh # Build + push + deploy frontend
├── docker-compose.yml     # Local development
└── README.md
```

---

## API Documentation

### Auth

#### `POST /auth/signup`
Register a new user.
```json
// Request
{ "email": "user@example.com", "password": "Secure1!", "full_name": "Jane" }

// Response 201
{ "access_token": "<jwt>", "token_type": "bearer" }
```

#### `POST /auth/login`
Authenticate.
```json
// Request
{ "email": "user@example.com", "password": "Secure1!" }

// Response 200
{ "access_token": "<jwt>", "token_type": "bearer" }
```

#### `GET /auth/me`
Returns authenticated user. Requires `Authorization: Bearer <token>`.
```json
{ "id": "uuid", "email": "user@example.com", "full_name": "Jane" }
```

---

### Meal Plan

All endpoints require `Authorization: Bearer <token>`.

#### `POST /meal-plan`
Create or update a meal plan. Auto-generates the grocery list.
```json
// Request
{
  "plan_date": "2024-07-04",
  "breakfast": "Oatmeal",
  "lunch": "Salad",
  "dinner": "Chicken with grilled vegetables",
  "budget_usd": 30.00
}

// Response 201 — includes generated grocery_items[]
```

#### `GET /meal-plan?plan_date=2024-07-04`
Retrieve a meal plan with its grocery items.

#### `GET /meal-plan/grocery-list?plan_date=2024-07-04`
Grocery list for a date. Each item includes name, quantity, unit, estimated cost, category, and substitution hint.

#### `GET /meal-plan/budget?plan_date=2024-07-04`
Budget feasibility check.
```json
{
  "feasible": true,
  "total_estimated_cost": 12.45,
  "budget_usd": 30.00,
  "message": "Budget is feasible. $17.55 remaining."
}
```

#### `GET /health`
Liveness probe. Returns `{ "status": "ok" }`.

---

## Local Development

### Prerequisites
- Docker Desktop
- Node.js 20+
- Python 3.12+

### Quick start with Docker Compose

```bash
# 1. Clone repo
git clone <repo-url> && cd promptwars-warmup-challenge

# 2. Create backend .env
cp backend/.env.example backend/.env
# Edit backend/.env — set a SECRET_KEY at minimum

# 3. Start all services
docker-compose up --build

# App:      http://localhost:5173
# API docs: http://localhost:8080/docs
# API:      http://localhost:8080
```

### Local dev without Docker

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env  # edit .env
uvicorn app.main:app --reload --port 8080

# Frontend
cd frontend
npm install
cp .env.example .env.local  # edit VITE_API_BASE_URL
npm run dev
```

---

## Deployment to GCP

### Step 1 — One-time project setup

```bash
export GCP_PROJECT_ID=your-project-id
export GCP_REGION=us-central1
export CLOUD_SQL_DB_PASS=a-strong-password
bash deploy/setup-gcp.sh
```

### Step 2 — Create secrets

```bash
export GCP_PROJECT_ID=your-project-id
export DATABASE_URL="postgresql+asyncpg://planner:a-strong-password@/planner?host=/cloudsql/PROJECT:REGION:INSTANCE"
bash deploy/setup-secrets.sh
```

Grant the service account access to each secret:
```bash
SA_EMAIL="cooking-planner-sa@${GCP_PROJECT_ID}.iam.gserviceaccount.com"
for SECRET in cooking-planner-secret-key cooking-planner-db-url; do
  gcloud secrets add-iam-policy-binding "${SECRET}" \
    --member="serviceAccount:${SA_EMAIL}" \
    --role="roles/secretmanager.secretAccessor" \
    --project="${GCP_PROJECT_ID}"
done
```

### Step 3 — Deploy backend

```bash
export GCP_PROJECT_ID=your-project-id
export GCP_REGION=us-central1
export CLOUD_SQL_CONNECTION_NAME="your-project:us-central1:cooking-planner-db"
export SERVICE_ACCOUNT_EMAIL="cooking-planner-sa@your-project.iam.gserviceaccount.com"
export FRONTEND_URL="https://cooking-planner-frontend-<hash>-uc.a.run.app"
bash deploy/deploy-backend.sh
# → Outputs BACKEND_URL
```

### Step 4 — Deploy frontend

```bash
export GCP_PROJECT_ID=your-project-id
export GCP_REGION=us-central1
export BACKEND_URL="https://cooking-planner-backend-<hash>-uc.a.run.app"
bash deploy/deploy-frontend.sh
# → Outputs FRONTEND_URL
```

### Step 5 — Custom domain (optional)

```bash
# Map custom domain to Cloud Run frontend service
gcloud run domain-mappings create \
  --service=cooking-planner-frontend \
  --domain=cooking.yourdomain.com \
  --region=us-central1

# Follow DNS verification instructions printed by the command.
# Cloud Run auto-provisions a managed TLS certificate (Let's Encrypt).
```

Then redeploy the backend with CORS updated:
```bash
export FRONTEND_URL="https://cooking.yourdomain.com"
bash deploy/deploy-backend.sh
```

---

## Testing the Live App

1. Navigate to the frontend URL (or custom domain)
2. Click **Sign Up** — register with email + password
3. Click **Meal Planner** → pick today's date
4. Enter meals (e.g. "Oatmeal", "Salad", "Chicken")
5. Add a budget (e.g. $25)
6. Click **Save & Generate Grocery List**
7. Navigate to **Grocery List** — check off items, see cost estimates and substitutions
8. Return to **Meal Planner → Budget** tab — verify feasibility result

### API smoke test (curl)

```bash
BASE=https://cooking-planner-backend-<hash>-uc.a.run.app

# Health check
curl ${BASE}/health

# Signup
TOKEN=$(curl -s -X POST ${BASE}/auth/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test1234!","full_name":"Tester"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])")

# Create meal plan
curl -s -X POST ${BASE}/meal-plan \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{"plan_date":"2024-07-04","breakfast":"Oatmeal","lunch":"Salad","dinner":"Chicken","budget_usd":30}'

# Get grocery list
curl -s "${BASE}/meal-plan/grocery-list?plan_date=2024-07-04" \
  -H "Authorization: Bearer ${TOKEN}"

# Budget check
curl -s "${BASE}/meal-plan/budget?plan_date=2024-07-04" \
  -H "Authorization: Bearer ${TOKEN}"
```

---

## Scalability Notes

- Cloud Run auto-scales to zero (no idle cost) and handles traffic spikes automatically
- `max-instances=10` on backend prevents runaway billing; adjust per traffic needs
- Database connection pool (`pool_size=5, max_overflow=10`) prevents connection exhaustion on scale-out
- PostgreSQL indices on `users.email`, `meal_plans.user_id`, and `meal_plans.plan_date` ensure O(log n) lookups
- Frontend is a static SPA served from nginx — essentially infinitely scalable
