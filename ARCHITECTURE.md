# Architecture Documentation

## Microservices Architecture Pattern

This application implements a **microservices architecture** where each service is:
- **Independently deployable**
- **Loosely coupled**
- **Highly cohesive**
- **Containerized with Docker**
- **Communicates via REST APIs**

## System Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                          CLIENT LAYER                             │
│                    (Web Browser / Mobile App)                     │
└───────────────────────────┬──────────────────────────────────────┘
                            │ HTTP/HTTPS
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                           │
│                                                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              Frontend (Next.js + Shadcn UI)                 │ │
│  │  - Server-Side Rendering (SSR)                             │ │
│  │  - React Components                                         │ │
│  │  - Tailwind CSS Styling                                     │ │
│  │  Port: 3000                                                 │ │
│  └────────────────────────────────────────────────────────────┘ │
└───────────────────────────┬──────────────────────────────────────┘
                            │ REST API
                            ↓
┌──────────────────────────────────────────────────────────────────┐
│                      API GATEWAY LAYER                            │
│                                                                    │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                   API Gateway (FastAPI)                     │ │
│  │  - Request Routing                                          │ │
│  │  - Response Aggregation                                     │ │
│  │  - Health Monitoring                                        │ │
│  │  - CORS Management                                          │ │
│  │  Port: 8000                                                 │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────┬──────┬──────┬──────┬──────┬─────────────────────────────────┘
      │      │      │      │      │
      │      │      │      │      │ Service-to-Service Communication
      ↓      ↓      ↓      ↓      ↓
┌──────────────────────────────────────────────────────────────────┐
│                    MICROSERVICES LAYER                            │
│                                                                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │Auth Service │  │  Nutrition  │  │ AI Service  │             │
│  │             │  │   Service   │  │             │             │
│  │- Signup     │  │- Log meals  │  │- Vision API │             │
│  │- Login      │  │- Daily stats│  │- Text API   │             │
│  │- JWT tokens │  │- Weekly data│  │- Analyze    │             │
│  │- Profiles   │  │- Tracking   │  │- Generate   │             │
│  │Port: 8001   │  │Port: 8002   │  │Port: 8003   │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
│                                                                    │
│  ┌─────────────┐  ┌──────────────────────────────┐              │
│  │Recipe Svc   │  │  Notification Service        │              │
│  │             │  │                              │              │
│  │- CRUD ops   │  │- Event handling              │              │
│  │- Search     │  │- RabbitMQ consumer           │              │
│  │- Filtering  │  │- Goal notifications          │              │
│  │- Upload     │  │- Real-time updates           │              │
│  │Port: 8004   │  │Port: 8005                    │              │
│  └─────────────┘  └──────────────────────────────┘              │
└───────┬───────────────┬──────────────┬───────────────────────────┘
        │               │              │
        ↓               ↓              ↓
┌──────────────────────────────────────────────────────────────────┐
│                     DATA & INTEGRATION LAYER                      │
│                                                                    │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐  │
│  │   Supabase     │  │    RabbitMQ    │  │    Groq AI       │  │
│  │                │  │                │  │                  │  │
│  │- PostgreSQL    │  │- Message Queue │  │- Vision Model    │  │
│  │- Auth          │  │- Event Bus     │  │- Text Model      │  │
│  │- Storage       │  │- Pub/Sub       │  │- LLaMA models    │  │
│  │- RLS           │  │Port: 5672      │  │                  │  │
│  └────────────────┘  │Port: 15672(UI) │  └──────────────────┘  │
│                      └────────────────┘                          │
└──────────────────────────────────────────────────────────────────┘
```

## Service Interactions

### 1. User Authentication Flow
```
User → Frontend → API Gateway → Auth Service → Supabase Auth
                                                     ↓
                                              JWT Token
                                                     ↓
                                  ← ← ← ← ← ← ← ← ← 
```

### 2. Nutrition Analysis Flow
```
User uploads image → Frontend → API Gateway → AI Service → Groq Vision API
                                                   ↓
                                          Nutrition Analysis
                                                   ↓
                                    → Nutrition Service → Supabase DB
                                                   ↓
                                         → RabbitMQ Event
                                                   ↓
                                    → Notification Service
```

### 3. Recipe Generation Flow
```
User provides ingredients → Frontend → API Gateway → AI Service → Groq Text API
                                                          ↓
                                                  Generated Recipe
                                                          ↓
                                          → Recipe Service → Supabase DB
                                                          ↓
                                                  ← ← ← User
```

## Design Patterns Used

### 1. **API Gateway Pattern**
- Single entry point for all client requests
- Handles routing, aggregation, and protocol translation
- Implemented in: `services/api-gateway/`

### 2. **Database per Service Pattern**
- Each service has its own data schema
- Services communicate through APIs, not direct DB access
- Supabase tables isolated by service responsibility

### 3. **Event-Driven Architecture**
- Services publish events to RabbitMQ
- Notification service subscribes to events
- Decouples services for scalability
- Implemented in: `services/notification-service/`

### 4. **Service Registry Pattern** (Implicit)
- Docker Compose provides service discovery
- Services communicate via container names
- Easy to replace with Consul/Eureka in production

### 5. **Backend for Frontend (BFF)**
- API Gateway serves as BFF
- Aggregates multiple service calls
- Example: `analyze-and-log` endpoint

## Communication Protocols

### Synchronous (REST API)
- Frontend ↔ API Gateway: HTTP/REST
- API Gateway ↔ Services: HTTP/REST
- Inter-service communication: HTTP/REST

### Asynchronous (Message Queue)
- Services → RabbitMQ: AMQP
- RabbitMQ → Notification Service: AMQP
- Used for: Events, notifications, background tasks

## Data Flow

### Write Operations
1. Client sends request to API Gateway
2. API Gateway authenticates with Auth Service
3. API Gateway routes to appropriate service
4. Service processes and writes to Supabase
5. Service publishes event to RabbitMQ (if needed)
6. Notification Service processes event
7. Response flows back to client

### Read Operations
1. Client requests data via API Gateway
2. API Gateway authenticates request
3. API Gateway queries appropriate service
4. Service fetches from Supabase
5. Response aggregated and returned to client

## Security Architecture

### Authentication & Authorization
```
┌──────────┐         ┌──────────────┐         ┌──────────────┐
│  Client  │ JWT     │ API Gateway  │ Verify  │ Auth Service │
│          │ ──────► │              │ ──────► │              │
│          │         │ (checks all  │         │ (validates)  │
│          │         │  requests)   │         │              │
└──────────┘         └──────────────┘         └──────────────┘
```

### Row Level Security (RLS)
- Enabled on all Supabase tables
- Users can only access their own data
- Service role key bypasses RLS for admin operations

### API Security
- JWT tokens for authentication
- CORS configured on all services
- Environment variables for secrets
- No service_role key exposed to frontend

## Scalability

### Horizontal Scaling
Each service can be scaled independently:
```bash
# Scale AI service to 3 instances
docker-compose up -d --scale ai-service=3

# Scale nutrition service to 2 instances
docker-compose up -d --scale nutrition-service=2
```

### Vertical Scaling
Adjust resource limits in docker-compose.yml:
```yaml
services:
  ai-service:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
```

## Resilience Patterns

### Health Checks
- All services expose `/health` endpoint
- API Gateway monitors service health
- Docker health checks for automatic restart

### Retry Logic
- API Gateway retries failed requests
- Exponential backoff for external APIs
- Circuit breaker pattern (future enhancement)

### Graceful Degradation
- Services continue operating if non-critical services fail
- Frontend shows appropriate error messages
- Data cached where possible

## Monitoring & Observability

### Logs
```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f auth-service
```

### Metrics (Future Enhancement)
- Prometheus for metrics collection
- Grafana for visualization
- Custom dashboards per service

### Tracing (Future Enhancement)
- Distributed tracing with Jaeger
- Request ID propagation across services
- Performance bottleneck identification

## Deployment Considerations

### Development
- Docker Compose for local development
- Hot reload enabled for services
- Separate .env for dev credentials

### Production
- Kubernetes for orchestration
- Helm charts for deployment
- CI/CD pipeline with GitHub Actions
- Separate Supabase projects per environment
- Load balancers for services
- CDN for frontend assets

## Future Enhancements

1. **Service Mesh** (Istio/Linkerd)
   - Advanced traffic management
   - mTLS between services
   - Better observability

2. **API Versioning**
   - Support multiple API versions
   - Gradual migration strategies

3. **Caching Layer** (Redis)
   - Cache frequent database queries
   - Session management
   - Rate limiting

4. **GraphQL Gateway**
   - Alternative to REST
   - Better for complex queries
   - Reduced over-fetching

5. **WebSocket Support**
   - Real-time notifications
   - Live nutrition updates
   - Chat features

## Conclusion

This microservices architecture provides:
- ✅ **Scalability** - Scale services independently
- ✅ **Maintainability** - Small, focused codebases
- ✅ **Flexibility** - Use different technologies per service
- ✅ **Resilience** - Failure isolation
- ✅ **Developer Productivity** - Parallel development
