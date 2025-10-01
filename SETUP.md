# 🚀 Local Setup Guide - AI Data Analyzer

This guide will help you get the AI Data Analyzer running on your local machine.

## Prerequisites

Make sure you have the following installed:
- **Docker** and **Docker Compose** (recommended) OR
- **Python 3.11+** and **Node.js 18+** and **PostgreSQL 15+** (for manual setup)

## Option 1: Docker Setup (Recommended) ⭐

This is the easiest way to run everything with one command.

### Step 1: Create Environment File

```bash
# Copy the example environment file
cp backend/.env.example backend/.env
```

Edit `backend/.env` if you have AWS Bedrock credentials (optional - app works without it).

### Step 2: Start All Services

```bash
# From the project root directory
cd backend
docker-compose up --build
```

This will start:
- **PostgreSQL** database on port 5432
- **Backend API** on port 8000
- **Frontend** on port 3000

### Step 3: Access the Application

- **Frontend**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

### Stop Services

```bash
# Press Ctrl+C to stop, then run:
docker-compose down

# To remove volumes as well:
docker-compose down -v
```

---

## Option 2: Manual Setup (Without Docker)

If you prefer to run services individually without Docker:

### Step 1: Setup Database

#### Windows (PostgreSQL installed locally)
```powershell
# Start PostgreSQL service
# Create database
psql -U postgres -c "CREATE USER dataanalyzer WITH PASSWORD 'password123';"
psql -U postgres -c "CREATE DATABASE dataanalyzer_db OWNER dataanalyzer;"
psql -U dataanalyzer -d dataanalyzer_db -f database/init.sql
```

#### Alternative: Use Docker for Database Only
```bash
docker run --name postgres-dev ^
  -e POSTGRES_USER=dataanalyzer ^
  -e POSTGRES_PASSWORD=password123 ^
  -e POSTGRES_DB=dataanalyzer_db ^
  -p 5432:5432 ^
  -d postgres:15-alpine
```

### Step 2: Setup Backend

```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Or for Command Prompt
.venv\Scripts\activate.bat

# Install dependencies
pip install -r requirements.txt

# Create .env file
copy .env.example .env

# Run the backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at http://localhost:8000

### Step 3: Setup Frontend

Open a **new terminal window**:

```powershell
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will be available at http://localhost:3000

---

## 🧪 Testing the Application

### 1. Health Check

Visit http://localhost:8000/health - you should see:
```json
{
  "status": "healthy",
  "service": "AI Data Analyzer",
  "version": "1.0.0"
}
```

### 2. Upload a Test File

1. Go to http://localhost:3000
2. Create a simple test CSV file:

```csv
name,age,salary,department
John Doe,30,50000,Engineering
Jane Smith,28,55000,Engineering
Bob Johnson,35,60000,Sales
Alice Williams,32,58000,Marketing
Charlie Brown,29,52000,Engineering
John Doe,30,50000,Engineering
```

Save as `test_data.csv` and upload it through the UI.

3. You should see:
   - Data cleaning results
   - AI insights
   - Interactive visualizations
   - Statistical analysis

---

## 🔧 Troubleshooting

### Port Already in Use

If you get "port already in use" errors:

```powershell
# Check what's using the port (Windows)
netstat -ano | findstr :8000
netstat -ano | findstr :3000
netstat -ano | findstr :5432

# Kill the process using the port
taskkill /PID <PID> /F
```

### Database Connection Issues

1. Make sure PostgreSQL is running
2. Check credentials in `backend/.env` match your setup
3. Verify database exists:
   ```bash
   psql -U dataanalyzer -d dataanalyzer_db -c "\dt"
   ```

### Frontend Not Connecting to Backend

1. Check backend is running: http://localhost:8000/health
2. Check CORS settings in `backend/app/main.py`
3. Clear browser cache and reload

### Docker Issues

```bash
# Clean up Docker completely
docker-compose down -v
docker system prune -a

# Rebuild from scratch
docker-compose up --build --force-recreate
```

### Python Dependencies Issues

```powershell
# Upgrade pip first
python -m pip install --upgrade pip

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

---

## 🎨 Features to Try

1. **File Upload**: CSV and Excel files up to 10MB
2. **Data Cleaning**: Automatic duplicate removal and missing value handling
3. **Outlier Detection**: Statistical outlier identification
4. **Correlation Analysis**: Find relationships between numeric columns
5. **AI Insights**: Get intelligent analysis of your data (requires AWS Bedrock)
6. **Visualizations**: Interactive charts and graphs

---

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🔐 AWS Bedrock Setup (Optional)

The app works without AWS credentials using rule-based insights. To enable AI features:

1. Set up AWS Bedrock account
2. Enable Claude models in your region
3. Create IAM user with Bedrock permissions
4. Update `backend/.env`:
   ```env
   AWS_REGION=us-east-1
   AWS_ACCESS_KEY_ID=your_actual_key
   AWS_SECRET_ACCESS_KEY=your_actual_secret
   CLAUDE_MODEL_ID=anthropic.claude-3-5-sonnet-20241022-v2:0
   ```

---

## 🛑 Shutting Down

### Docker:
```bash
docker-compose down
```

### Manual Setup:
- Press `Ctrl+C` in both terminal windows (backend and frontend)
- Deactivate Python virtual environment: `deactivate`

---

## 📞 Need Help?

- Check the main [README.md](README.md) for more information
- Review error logs in terminal
- Check browser console for frontend errors (F12)

---

**Happy Analyzing! 📊🚀**


