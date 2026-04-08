# NutriSnap Backend Architecture Blueprint

## 1. System Overview
NutriSnap is a production-ready health-tech platform tailored for Indian users, providing AI-powered nutrition intelligence, calorie tracking, and coaching.

The backend is designed using a Microservices-oriented architecture (initially a scalable modular monolith that can be split as traffic grows) driven by **FastAPI**.

**Core Technology Stack:**
- **API Framework:** FastAPI (Python) - *chosen for high performance, async support, and auto-generated OpenAPI docs.*
- **Primary Database:** PostgreSQL - *relational data integrity for users, logs, and billing.*
- **Caching & Message Broker:** Redis - *for session management, rate limiting, and caching.*
- **Search & Analytics:** Elasticsearch - *for blazing fast, typo-tolerant food database queries.*
- **Asynchronous Tasks:** Celery + Redis - *for background jobs, push notifications, and data synching.*
- **Cloud Storage:** AWS S3 (or Google Cloud Storage) - *for profile assets and AI meal image uploads.*
- **Deployment & Orchestration:** Docker & Kubernetes (EKS/GKE).

---

## 2. ASCII Architecture Diagram

```text
                                  +-------------------+
                                  |   Flutter App     |
                                  | (Mobile / Watch)  |
                                  +---------+---------+
                                            |
                                      [HTTPS / WSS]
                                            |
                                  +---------v---------+
                                  |    API Gateway    |  <-- Rate Limiting, Auth Validation,
                                  |  (Nginx/Kong/AWS) |      Routing, SSL Termination
                                  +----+---------+----+
                                       |         |
            +--------------------------+         +-------------------------------+
            |                                                                    |
  +---------v---------+                                                +---------v---------+
  |   Auth & User     |                                                |   Diet & Core     |
  |   Microservice    |                                                |   Microservice    |
  | (FastAPI + JWT)   |                                                | (FastAPI)         |
  +---------+---------+                                                +---------+---------+
            |                                                                    |
            +-------------------------------+------------------------------------+
                                            |
                                  +---------v---------+
                                  |  AI & Processing  |  <-- GPU Nodes / External AI APIs
                                  |   Microservice    |  <-- AI Food Rec., AI Coach
                                  +---------+---------+
                                            |
          +---------------------------------+------------------------------------------+
          |                                 |                                          |
  +-------v-------+                 +-------v-------+                          +-------v-------+
  |  PostgreSQL   |                 |     Redis     |                          | Elasticsearch |
  | (Core Data)   |                 | (Cache / Pub) |                          | (Food Search) |
  +-------+-------+                 +-------+-------+                          +-------+-------+
          |                                 |
  +-------v-------+                 +-------v-------+
  |   S3 / GCS    |                 | Celery Worker |
  | (Images/Docs) |                 | (Async Jobs)  |
  +---------------+                 +---------------+
```

---

## 3. Microservice Responsibilities

For early-stage flexibility, these domains can live in one repository but should be logically bounded so they can securely split into microservices.

### 3.1. API Gateway
- **Responsibilities:** Request routing, SSL termination, global rate limiting, IP banning, CORS, and initial token validation.
- **Tools:** Kong, AWS API Gateway, or Nginx.

### 3.2. IAM (Identity & Access Management) Service
- **Responsibilities:** 
  - User registration, login, JWT/OAuth2 token issuance.
  - Profile management & onboarding configs.
  - Subscription management (webhook handling for Razorpay/Stripe, tier validations).
- **Data Encapsulation:** User Profiles, Credentials, Subscription Status.

### 3.3. Nutrition & Tracking Core Service
- **Responsibilities:** 
  - Daily calorie tracking, macronutrient math and meal logging.
  - Weight tracking and progress analytics aggregations.
  - CRUD operations for custom food items.
- **Data Encapsulation:** User logs, weight history, daily summaries.

### 3.4. Food Catalog & Search Service 
- **Responsibilities:** 
  - Exposing the centralized food database via Elasticsearch.
  - Handing autocomplete, fuzzy matching for localized Indian dishes.
  - Barcode food scanning (Local lookup -> Fallback to OpenFoodFacts/FatSecret APIs).

### 3.5. AI & Computer Vision Service
- **Responsibilities:**
  - **AI Food Recognition:** Processes images (S3 URLs), runs via ML models or external APIs (e.g., Gemini Vision / GPT-4V), returns inferred foods and portions.
  - **AI Diet Coach:** Chatbot API providing contextual diet plans based on the user's daily goals and historical data.

### 3.6. Background Processing (Celery Workers)
- **Responsibilities:**
  - Sending push notifications, emails, and reminders.
  - Periodic aggregation of weekly/monthly user progress.
  - Handling heavy third-party integrations asynchronously.

---

## 4. API Gateway & Routing Design (FastAPI)

FastAPI provides native asynchronous I/O and automatic OpenAPI documentation.

### Core Endpoints

**Auth & Users:**
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login` (Returns JWT)
- `GET /api/v1/users/me`
- `POST /api/v1/users/subscription/webhook`

**Food & Logging:**
- `GET /api/v1/food/search?q={query}` (Proxies to Elasticsearch)
- `GET /api/v1/food/barcode/{barcode}`
- `POST /api/v1/logs/meals`
- `GET /api/v1/logs/daily?date=YYYY-MM-DD`
- `POST /api/v1/logs/weight`

**AI Features:**
- `POST /api/v1/ai/recognize-food` (Accepts multipart/form-data image)
- `POST /api/v1/ai/coach/chat` (Accepts text payload and user context)

---

## 5. Caching Strategy (Redis)

To ensure low latency and high throughput:
1. **Session & Auth Caching:** JWT blacklisting and RBAC role caching.
2. **Food Item Search Caching:** frequently searched terms and highly popular generic items are cached in Redis to bypass Elasticsearch.
3. **Daily Log Cache:** A user's current day`s daily summary (calories consumed vs. goal) is cached in Redis and invalidated/updated upon every new meal log entry. This powers the main dashboard instantly.
4. **Rate Limiting:** Sliding window limits leveraging Redis to protect AI and external API endpoints from abuse.

---

## 6. Integration Roadmap (Future Features)

**Wearable Integrations (Apple Watch, Samsung Galaxy, Fitbit):**
- **Strategy:** Mobile devices aggregate HealthKit/Google Fit data and send batched payloads to `POST /api/v1/integrations/health-sync`.
- **Backend:** Celery workers process the webhook/payload, calculating net caloric adjustments asynchronously without blocking API responses.

**DNA-based Nutrition & AI Grocery Planning:**
- **DNA Insights:** File uploads (raw DNA data) securely dropped into S3. Celery triggers an intensive background job to parse markers, generating a persistent `GeneticProfile` model tied to the user.
- **AI Grocery Planning:** Run as a weekly async Cron job. An AI orchestrator compiles user preferences, recent logs, and DNA profile to generate localized Indian grocery lists, delivered via Push Notification.

---

## 7. Scalability Plan

### 10k Users (Launch / Early Stage)
- **Architecture:** Modular Monolith FastAPI app. Deployed to 2-3 container instances behind an Application Load Balancer.
- **Database:** Single PostgreSQL RDS instance with automated backups. Managed Redis.
- **Search:** Small Managed Elasticsearch cluster.
- **Focus:** Application correctness, rapid feature iteration, and acquiring product-market fit.

### 100k Users (Growth Stage)
- **Architecture:** Extract AI features and Image Processing into separate microservices due to differing compute dependencies (GPU vs CPU memory limits). Scale core API to 10-20 Kubernetes Pods.
- **Database:** Introduce PostgreSQL Read Replicas. Route heavy read queries (dashboard analytics, report generation) to the replica.
- **Caching:** Aggressive Redis caching. Move static assets completely behind a CDN (CloudFront).
- **Processing:** Scale Celery worker pools horizontally to handle notification bursts and increased background tasks.

### 1M+ Users (Scale Stage)
- **Architecture:** Full Domain-Driven Microservices (Auth, Logging, Food DB, Payment, AI) communicating via events (Kafka) or gRPC to reduce HTTP overhead.
- **Database:** Database sharding or horizontal partitioning by User IDs. Dedicated Database clusters for Food Catalog versus User Tracking.
- **Infrastructure:** Multi-AZ Kubernetes autoscaling (using KEDA based on Celery queue metrics). 
- **AI Optimization:** Shift light AI operations (barcode inference, initial image crop) to the edge (Flutter client via TFLite). Consolidate heavy AI using dedicated inferencing endpoints (Triton Server). 
