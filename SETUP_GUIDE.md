# Quick Setup Guide

This is a quick reference for setting up and running the Smart Task Analyzer.

## Prerequisites

- Python 3.8+
- pip
- Modern web browser

## Quick Start (5 minutes)

### 1. Install Backend

```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Start server
python manage.py runserver
```

Backend will be running at: `http://localhost:8000`

### 2. Open Frontend

Simply open `frontend/index.html` in your browser, or:

```bash
# Optional: Use a local server
cd frontend
python -m http.server 8080
```

Then open: `http://localhost:8080`

### 3. Test It Out

1. Add a few tasks using the form, or
2. Copy the contents of `sample_tasks.json` and paste into the "Bulk JSON Input" tab
3. Click "Analyze Tasks"
4. Try different strategies!

## Running Tests

```bash
cd backend
python manage.py test tasks
```

## Troubleshooting

### "Module not found" error
- Make sure virtual environment is activated
- Run `pip install -r requirements.txt` again

### "CORS error" in browser
- Ensure backend is running on port 8000
- Check that `django-cors-headers` is installed

### Frontend not connecting to API
- Verify backend is running at `http://localhost:8000`
- Check browser console for error messages
- Update `API_BASE_URL` in `frontend/script.js` if using different port

## API Endpoints

Once backend is running, test with:

```bash
# Health check
curl http://localhost:8000/api/health/

# Analyze tasks (example)
curl -X POST http://localhost:8000/api/tasks/analyze/ \
  -H "Content-Type: application/json" \
  -d '{
    "tasks": [{
      "id": 1,
      "title": "Test task",
      "due_date": "2025-12-01",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": []
    }],
    "strategy": "smart_balance"
  }'
```

## Sample Data

Use `sample_tasks.json` for testing:
- 10 realistic tasks
- Various due dates, efforts, and importance levels
- Some with dependencies
- Great for testing all strategies

## Next Steps

Read the full `README.md` for:
- Detailed algorithm explanation
- Design decisions
- API documentation
- Testing information
- Future improvements

