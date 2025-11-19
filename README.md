# Nutrition App - Microservices Architecture

AI-Powered Recipe & Nutrition Analysis Application built with microservices architecture using FastAPI backend services, Next.js frontend, Groq AI, and Supabase database.

![Architecture Diagram](docs/architecture-diagram.png)

## 🏗️ Architecture Overview

This application follows a **microservices architecture** pattern with the following services:

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                 │
│                    Next.js + Shadcn UI                          │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ↓
┌─────────────────────────────────────────────────────────────────┐
│                      API GATEWAY                                 │
│                  FastAPI (Port 8000)                            │
│         Routes requests to microservices                         │
└─────┬───────┬───────┬────────┬────────┬──────────────────────────┘
      │       │       │        │        │
      ↓       ↓       ↓        ↓        ↓
┌─────────┐ ┌──────┐ ┌────┐ ┌───────┐ ┌──────────────┐
│  AUTH   │ │NUTRI │ │ AI │ │RECIPE │ │NOTIFICATION  │
│SERVICE  │ │TION  │ │SVC │ │SERVICE│ │   SERVICE    │
│:8001    │ │:8002 │ │8003│ │:8004  │ │    :8005     │
└────┬────┘ └───┬──┘ └──┬─┘ └───┬───┘ └───────┬──────┘
     │          │       │       │              │
     └──────────┴───────┴───────┴──────────────┘
                        │
                        ↓
            ┌───────────────────────┐
            │  SUPABASE DATABASE    │
            │  (PostgreSQL + Auth)  │
            └───────────────────────┘
                        │
            ┌───────────┴────────────┐
            │                        │
            ↓                        ↓
     ┌────────────┐          ┌─────────────┐
     │  GROQ AI   │          │  RabbitMQ   │
     │  (Vision   │          │  (Events)   │
     │  + Text)   │          └─────────────┘
     └────────────┘
```

## 📦 Services

### 1. **API Gateway** (Port 8000)
- Central entry point for all client requests
- Routes requests to appropriate microservices
- Aggregates responses for complex operations
- Health check endpoint for all services

### 2. **Auth Service** (Port 8001)
- User registration and authentication
- JWT token management
- User profile management
- Dietary preferences and nutrition goals

### 3. **Nutrition Service** (Port 8002)
- Meal logging and tracking
- Daily nutrition summaries
- Weekly statistics
- Integration with AI service for analysis

### 4. **AI Service** (Port 8003)
- Nutrition analysis from food images (Groq Vision API)
- Recipe generation from ingredients (Groq Text API)
- Ingredient recognition from images

### 5. **Recipe Service** (Port 8004)
- Recipe CRUD operations
- Recipe search and filtering
- Public/private recipe management
- Image upload for recipes

### 6. **Notification Service** (Port 8005)
- Event-driven notifications via RabbitMQ
- Goal achievement notifications
- Recipe creation notifications
- Real-time notification delivery

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Supabase account (for database and auth)
- Groq API key (for AI features)

### Setup Instructions

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd nutrition-app-microservices
```

2. **Set up environment variables**
```bash
# Copy the example env file
cp .env.example .env

# Edit .env with your credentials
nano .env
```

Required environment variables:
```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_SERVICE_KEY=your_supabase_service_role_key
GROQ_API_KEY=your_groq_api_key
```

3. **Set up Supabase database**
- Go to your Supabase project SQL Editor
- Run the SQL commands from `database/schema.sql`
- Create storage buckets: `recipe-images` and `dish-images`

4. **Build and run with Docker Compose**
```bash
# Build all services
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

5. **Access the application**
- Frontend: http://localhost:3000
- API Gateway: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- RabbitMQ Management: http://localhost:15672 (guest/guest)

### Individual Service Ports

- API Gateway: `http://localhost:8000`
- Auth Service: `http://localhost:8001`
- Nutrition Service: `http://localhost:8002`
- AI Service: `http://localhost:8003`
- Recipe Service: `http://localhost:8004`
- Notification Service: `http://localhost:8005`
- RabbitMQ: `http://localhost:15672`
- Frontend: `http://localhost:3000`

## 🛠️ Development

### Running Services Individually

Each service can be run independently for development:

```bash
# Auth Service
cd services/auth-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload

# Nutrition Service
cd services/nutrition-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8002 --reload

# AI Service
cd services/ai-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8003 --reload

# Recipe Service
cd services/recipe-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8004 --reload

# Notification Service
cd services/notification-service
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8005 --reload

# API Gateway
cd services/api-gateway
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Frontend
cd frontend
npm install
npm run dev
```

## 📁 Project Structure

```
nutrition-app-microservices/
├── services/
│   ├── api-gateway/           # API Gateway service
│   │   ├── app/
│   │   │   └── main.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── auth-service/          # Authentication service
│   │   ├── app/
│   │   │   └── main.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── nutrition-service/     # Nutrition tracking service
│   │   ├── app/
│   │   │   └── main.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── ai-service/            # AI-powered analysis service
│   │   ├── app/
│   │   │   └── main.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   ├── recipe-service/        # Recipe management service
│   │   ├── app/
│   │   │   └── main.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   └── notification-service/  # Notification & events service
│       ├── app/
│       │   └── main.py
│       ├── Dockerfile
│       └── requirements.txt
│
├── frontend/                  # Next.js frontend
│   ├── app/
│   │   ├── page.tsx
│   │   └── layout.tsx
│   ├── components/
│   ├── lib/
│   │   └── api-client.ts
│   ├── Dockerfile
│   └── package.json
│
├── database/
│   └── schema.sql             # Supabase database schema
│
├── docker-compose.yml         # Docker Compose configuration
├── .env.example               # Environment variables template
└── README.md                  # This file
```

## 🔧 Technology Stack

### Backend Services
- **Framework**: FastAPI 0.115+
- **Language**: Python 3.11
- **Database**: Supabase (PostgreSQL)
- **Authentication**: Supabase Auth (JWT)
- **Message Queue**: RabbitMQ
- **AI**: Groq API (Vision + Text models)
- **Containerization**: Docker

### Frontend
- **Framework**: Next.js 15+ (App Router) with React 19
- **Language**: TypeScript 5
- **Styling**: Tailwind CSS 3.4
- **UI Components**: Shadcn UI (Radix UI primitives)
- **Icons**: Lucide React
- **State Management**: React Context API
- **HTTP Client**: Fetch API with comprehensive API client (20+ endpoints)

**Features Implemented**:
- ✅ Authentication flow (login, signup, session management)
- ✅ Landing page with hero section and public recipes
- ✅ Responsive navigation with mobile support
- ✅ AuthContext for global state
- ✅ Browser notifications for goals
- ✅ Professional UI components (Card, Badge, Input, Label, Button)

**Pages**: `/`, `/auth/sign-in`, `/auth/sign-up`

See [FRONTEND_ENHANCEMENTS.md](./FRONTEND_ENHANCEMENTS.md) for details.

### Infrastructure
- **Orchestration**: Docker Compose
- **Database**: Supabase (PostgreSQL + Auth + Storage)
- **Message Broker**: RabbitMQ
- **AI Provider**: Groq

## 📚 API Documentation

### API Gateway Endpoints

#### Authentication
- `POST /api/auth/signup` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user profile
- `POST /api/auth/logout` - Logout user
- `PATCH /api/auth/dietary-preferences` - Update dietary preferences
- `PATCH /api/auth/nutrition-goals` - Update nutrition goals

#### Nutrition
- `POST /api/nutrition/analyze-and-log` - Analyze dish image and log meal
- `POST /api/nutrition/log-meal` - Log a meal
- `GET /api/nutrition/daily-log` - Get daily nutrition log
- `GET /api/nutrition/daily-stats` - Get daily statistics
- `GET /api/nutrition/weekly-stats` - Get weekly statistics

#### AI
- `POST /api/ai/analyze-nutrition` - Analyze nutrition from image
- `POST /api/ai/recognize-ingredients` - Recognize ingredients from image
- `POST /api/ai/generate-recipe` - Generate recipe from ingredients

#### Recipes
- `POST /api/recipes` - Create new recipe
- `GET /api/recipes` - List recipes with filters
- `GET /api/recipes/{id}` - Get single recipe
- `PUT /api/recipes/{id}` - Update recipe
- `DELETE /api/recipes/{id}` - Delete recipe
- `POST /api/recipes/generate-and-save` - Generate recipe with AI and save

#### Notifications
- `GET /api/notifications` - Get user notifications
- `POST /api/notifications/{id}/read` - Mark notification as read
- `DELETE /api/notifications` - Clear all notifications

### Interactive API Documentation

Each service provides Swagger UI documentation:
- API Gateway: http://localhost:8000/docs
- Auth Service: http://localhost:8001/docs
- Nutrition Service: http://localhost:8002/docs
- AI Service: http://localhost:8003/docs
- Recipe Service: http://localhost:8004/docs
- Notification Service: http://localhost:8005/docs

## 🌟 Features

### Core Features
- 📸 **Food Photo Analysis** - Take photos of dishes for instant nutrition information
- 🥗 **AI Recipe Generation** - Generate recipes from ingredient photos or text
- 📊 **Nutrition Tracking** - Track daily meals and nutrition statistics
- 🔍 **Recipe Search** - Search recipes by cuisine, difficulty, cooking time
- 🔔 **Real-time Notifications** - Get notified when reaching daily goals

### User Features
- 👤 User authentication and profile management
- 🥑 Dietary restrictions and preferences
- 🎯 Daily calorie and protein goals
- 📈 Weekly nutrition statistics
- 🍽️ Meal type categorization (breakfast, lunch, dinner, snack)

### Recipe Features
- ✨ AI-powered recipe generation
- 📝 Step-by-step instructions
- 🥘 Ingredient lists with measurements
- ⏱️ Prep and cook time estimates
- 🏷️ Tags and dietary restriction filters
- 🌍 Multiple cuisine types
- 👨‍🍳 Difficulty levels (Easy, Medium, Hard)

## 🔒 Security

- JWT-based authentication
- Row Level Security (RLS) in Supabase
- Service-to-service authentication
- CORS configuration
- Environment variable management
- Secure password handling

## 📊 Monitoring

### Health Checks
```bash
# Check all services health
curl http://localhost:8000/health

# Individual service health
curl http://localhost:8001/health  # Auth
curl http://localhost:8002/health  # Nutrition
curl http://localhost:8003/health  # AI
curl http://localhost:8004/health  # Recipe
curl http://localhost:8005/health  # Notification
```

### RabbitMQ Management
- Access RabbitMQ management UI: http://localhost:15672
- Default credentials: guest/guest
- Monitor queues, exchanges, and messages

## 🧪 Testing

```bash
# Run tests for a specific service
cd services/auth-service
pytest

# Run all tests
docker-compose -f docker-compose.test.yml up
```

## 🚢 Deployment

### Production Deployment Options

1. **Kubernetes**
   - Use Kubernetes manifests (coming soon)
   - Deploy to GKE, EKS, or AKS

2. **Docker Swarm**
   - Use Docker Swarm for orchestration
   - Scale services independently

3. **Individual Hosting**
   - Deploy services to separate servers
   - Use reverse proxy (Nginx/Traefik)

### Environment Configuration

For production, update these in your `.env`:
```env
# Use production Supabase project
SUPABASE_URL=https://your-prod-project.supabase.co
SUPABASE_SERVICE_KEY=your_prod_service_key

# Use production Groq API key
GROQ_API_KEY=your_prod_groq_key

# Update service URLs if not using Docker Compose
AUTH_SERVICE_URL=https://auth.yourdomain.com
# ... etc
```

## 🐛 Troubleshooting

### Services won't start
```bash
# Check logs
docker-compose logs -f [service-name]

# Rebuild containers
docker-compose build --no-cache
docker-compose up -d
```

### Database connection issues
- Verify Supabase credentials in `.env`
- Check Supabase project status
- Ensure database schema is created

### RabbitMQ connection issues
```bash
# Restart RabbitMQ
docker-compose restart rabbitmq

# Check RabbitMQ logs
docker-compose logs rabbitmq
```

### AI Service errors
- Verify Groq API key is valid
- Check Groq API quota/limits
- Review AI service logs for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework for building APIs
- [Next.js](https://nextjs.org/) - React framework for production
- [Shadcn UI](https://ui.shadcn.com/) - Beautiful UI components
- [Supabase](https://supabase.com/) - Open source Firebase alternative
- [Groq](https://groq.com/) - Fast AI inference
- [RabbitMQ](https://www.rabbitmq.com/) - Message broker

## 📧 Support

For questions or issues:
- Open a GitHub issue
- Email: your-email@example.com

---

**Built with ❤️ using Microservices Architecture**