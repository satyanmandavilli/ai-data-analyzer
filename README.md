# 🤖 AI Data Analyzer

An intelligent data cleaning and analysis application powered by AWS Bedrock's Claude Sonnet models. Upload your datasets and get AI-powered insights, automated cleaning, outlier detection, and beautiful visualizations.

![AI Data Analyzer](https://img.shields.io/badge/AI-Powered-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![React](https://img.shields.io/badge/React-18+-blue.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)

## ✨ Features

- **🧹 Intelligent Data Cleaning**: AI-powered duplicate removal, missing value handling, and data standardization
- **🎯 Outlier Detection**: Statistical methods including IQR, Z-score, and Isolation Forest
- **📈 Trend Analysis**: Monthly patterns, seasonality detection, and growth rate calculations  
- **📊 Interactive Visualizations**: Data quality charts, correlation matrices, and trend graphs
- **🔍 Data Profiling**: Comprehensive data quality assessment and metrics
- **💾 Persistent Storage**: PostgreSQL backend with job tracking and results storage
- **🚀 Modern Stack**: FastAPI backend, React frontend, Docker containerization

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   React SPA     │    │   FastAPI API    │    │   PostgreSQL    │
│                 │    │                  │    │                 │
│  • File Upload  │◄──►│  • Data Processing│◄──►│  • Job Storage  │
│  • Visualizations│    │  • AI Integration │    │  • Metadata     │
│  • Results Display│   │  • Chart Generation│   │  • Raw/Clean Data│
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   AWS Bedrock   │
                       │  Claude Sonnet  │
                       └─────────────────┘
```

## 🚀 Quick Start

### Using Docker (Recommended) - Windows

Simply run the quick-start script:

**PowerShell:**
```powershell
.\quick-start.ps1
```

**Command Prompt:**
```cmd
quick-start.bat
```

This will:
- ✅ Check Docker installation
- ✅ Create `.env` file from template
- ✅ Start all services (database, backend, frontend)
- ✅ Show service URLs

**To stop services:**
```powershell
.\stop-services.ps1
# or
.\stop-services.bat
```

### Manual Docker Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/ai-data-analyzer.git
   cd ai-data-analyzer
   ```

2. **Set up environment variables**
   ```bash
   cp backend/.env.example backend/.env
   # Edit backend/.env with your AWS credentials (optional for demo mode)
   ```

3. **Start the application stack**
   ```bash
   cd backend
   docker-compose up --build
   ```

4. **Access the application**
   - **Frontend**: http://localhost:3000
   - **API Documentation**: http://localhost:8000/docs
   - **Health Check**: http://localhost:8000/health

5. **Upload the sample data**
   - Use the included `sample-data.csv` file to test the application

### Local Development

#### Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### Frontend Setup
```bash
cd frontend
npm install
npm start
```

#### Database Setup
```bash
# Using Docker
docker run --name postgres-dev -e POSTGRES_PASSWORD=password123 -p 5432:5432 -d postgres:15

# Or install PostgreSQL locally and create database
createdb dataanalyzer_db
psql -d dataanalyzer_db -f database/init.sql
```

## 📊 Supported File Formats

- **CSV** (.csv)
- **Excel** (.xlsx, .xls)
- **Maximum file size**: 10MB

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the `backend` directory:

```env
# Database
DATABASE_URL=postgresql://dataanalyzer:password123@localhost:5432/dataanalyzer_db

# AWS Bedrock (Optional - app works without it)
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
CLAUDE_MODEL_ID=anthropic.claude-3-5-sonnet-20241022-v2:0

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
```

### AWS Bedrock Setup (Optional)

1. **Enable Claude Models** in AWS Bedrock console
2. **Create IAM User** with Bedrock permissions:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "bedrock:InvokeModel"
         ],
         "Resource": "arn:aws:bedrock:*::foundation-model/anthropic.claude-*"
       }
     ]
   }
   ```

## 📁 Project Structure

```
ai-data-analyzer/
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI app entry point
│   │   ├── database.py        # Database configuration
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── services/          # Business logic services
│   │   │   ├── ai_service.py     # AWS Bedrock integration
│   │   │   ├── data_service.py   # Data processing
│   │   │   └── chart_service.py  # Visualization generation
│   │   └── utils/             # Utility functions
│   │       ├── outlier_detection.py
│   │       └── trend_analysis.py
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile            # Backend container
│   └── docker-compose.yml    # Full stack orchestration
├── frontend/                  # React application
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── services/         # API integration
│   │   └── styles/          # CSS styles
│   ├── package.json         # Node.js dependencies
│   └── Dockerfile           # Frontend container
├── database/
│   └── init.sql             # Database initialization
└── README.md
```

## 🛠️ API Endpoints

### Core Endpoints
- `POST /api/analyze` - Upload and analyze dataset
- `GET /api/jobs/{job_id}` - Get analysis results
- `GET /api/jobs` - List all analysis jobs
- `DELETE /api/jobs/{job_id}` - Delete analysis job

### Utility Endpoints  
- `GET /health` - Health check
- `GET /` - API information

Full API documentation available at `/docs` when running the server.

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests  
cd frontend
npm test

# Integration tests
docker-compose -f backend/docker-compose.yml up -d
# Run your integration test suite
```

## 🚢 Deployment

### Docker Production Build

```bash
# Build production images
docker build -f backend/Dockerfile -t ai-data-analyzer-backend ./backend
docker build -f frontend/Dockerfile -t ai-data-analyzer-frontend ./frontend

# Deploy to your container registry
docker tag ai-data-analyzer-backend your-registry/ai-data-analyzer-backend:latest
docker push your-registry/ai-data-analyzer-backend:latest
```

### Cloud Deployment Options

- **AWS ECS/EKS**: Use provided Dockerfiles with ECS task definitions
- **Google Cloud Run**: Deploy containers with automatic scaling
- **Azure Container Apps**: Serverless container deployment
- **Railway/Render**: Simple git-based deployments

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **AWS Bedrock** for Claude Sonnet AI capabilities
- **FastAPI** for the high-performance Python web framework
- **React + Material-UI** for the beautiful user interface
- **PostgreSQL** for reliable data storage

## 📞 Support

- 📧 Email: your.email@example.com  
- 🐛 Issues: [GitHub Issues](https://github.com/YOUR_USERNAME/ai-data-analyzer/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/YOUR_USERNAME/ai-data-analyzer/discussions)

---

Made with ❤️ by [Your Name](https://github.com/YOUR_USERNAME)
