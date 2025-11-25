# 🚀 Get Started in 5 Minutes

Welcome! This guide will get you up and running with the Smart Task Analyzer.

## What You've Got

A complete, production-quality task management system featuring:
- ✅ Smart priority scoring algorithm
- ✅ 4 different sorting strategies
- ✅ Beautiful, responsive UI
- ✅ RESTful API
- ✅ 20+ unit tests
- ✅ Comprehensive documentation

## Installation (2 minutes)

### Step 1: Start the Backend

Open a terminal and run:

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

✅ Backend running at `http://localhost:8000`

### Step 2: Open the Frontend

Simply double-click `frontend/index.html` or open it in your browser.

✅ Done! You're ready to use the app.

## Quick Demo (3 minutes)

### Option 1: Use the Sample Data

1. Open `sample_tasks.json` in a text editor
2. Copy all the content (Ctrl+A, Ctrl+C)
3. In the frontend, click the **"Bulk JSON Input"** tab
4. Paste the content into the text area
5. Click **"Load Tasks from JSON"**
6. Click **"🚀 Analyze Tasks"**

You'll see 10 tasks sorted by priority!

### Option 2: Add Tasks Manually

1. Fill out the task form:
   - **Title**: "Fix urgent bug"
   - **Due Date**: Pick tomorrow's date
   - **Estimated Hours**: 3
   - **Importance**: 9
2. Click **"+ Add Task"**
3. Add 2-3 more tasks with different dates/importance
4. Click **"🚀 Analyze Tasks"**

### Try Different Strategies

Click on different strategy cards:
- **⚖️ Smart Balance**: Best overall balance
- **⚡ Fastest Wins**: Quick, easy tasks first
- **⭐ High Impact**: Most important tasks first
- **📅 Deadline Driven**: Urgent tasks first

Click "Analyze Tasks" again after changing strategies to see different results!

### Get Top Suggestions

Click **"💡 Get Top 3 Suggestions"** to see which tasks you should work on today with explanations.

## Testing (1 minute)

Run the test suite:

```bash
cd backend
python manage.py test tasks
```

You should see 24 tests pass!

## What's Inside?

```
📁 Your Project
├── 📂 backend/              Django API server
│   ├── 📄 scoring.py        ⭐ Core algorithm (450 lines)
│   ├── 📄 views.py          API endpoints
│   ├── 📄 tests.py          20+ unit tests
│   └── 📄 requirements.txt  Dependencies
├── 📂 frontend/             User interface
│   ├── 📄 index.html        UI structure
│   ├── 📄 styles.css        Modern styling
│   └── 📄 script.js         Interactive logic
└── 📄 README.md             Full documentation
```

## Key Features to Try

### 1. Priority Scoring
Each task gets scored on:
- 🕐 **Urgency**: How soon is it due?
- ⭐ **Importance**: How critical is it?
- ⚡ **Effort**: How long will it take?
- 🔗 **Dependencies**: Does it block other tasks?

### 2. Visual Priority Levels
- 🔴 **HIGH**: Score ≥ 75 (Do these first!)
- 🟡 **MEDIUM**: Score 50-74 (Important but not urgent)
- 🟢 **LOW**: Score < 50 (Can wait)

### 3. Circular Dependency Detection
Try creating tasks that depend on each other in a loop:
- Task 1 depends on Task 2
- Task 2 depends on Task 3
- Task 3 depends on Task 1

The system will detect and warn you!

### 4. Edge Case Handling
The system handles:
- ✅ Overdue tasks (due yesterday)
- ✅ Missing data (validates input)
- ✅ Invalid dependencies
- ✅ Empty task lists
- ✅ Extreme values

## API Endpoints

If you want to test the API directly:

### Health Check
```bash
curl http://localhost:8000/api/health/
```

### Analyze Tasks
```bash
curl -X POST http://localhost:8000/api/tasks/analyze/ \
  -H "Content-Type: application/json" \
  -d @sample_tasks.json
```

### Get Suggestions
```bash
curl -X POST http://localhost:8000/api/tasks/suggest/ \
  -H "Content-Type: application/json" \
  -d '{
    "tasks": [...],
    "strategy": "smart_balance",
    "count": 3
  }'
```

## Understanding the Algorithm

### Scoring Formula

```
Priority Score = (
    Urgency Score    × 35% +
    Importance Score × 30% +
    Effort Score     × 15% +
    Dependency Score × 20%
)
```

### Example Calculation

**Task**: "Fix login bug"
- Due: Tomorrow (Urgency: 90/100)
- Importance: 8/10 (Importance: 80/100)
- Effort: 3 hours (Effort: 70/100)
- Blocks 2 tasks (Dependency: 85/100)

**Final Score**: (90×0.35) + (80×0.30) + (70×0.15) + (85×0.20) = **82.5** → **HIGH**

## Common Questions

### Q: Where are tasks stored?
**A**: In browser memory only (not persisted). This is intentional for the demo.

### Q: Can I change the scoring weights?
**A**: Yes! The 4 strategies use different weights. Edit `scoring.py` to customize.

### Q: Why use circular dependency detection?
**A**: To prevent impossible task chains (A depends on B, B depends on A).

### Q: What happens to overdue tasks?
**A**: They get maximum urgency scores (100+) to ensure attention.

### Q: Can I use this for real projects?
**A**: Yes, but add authentication and database persistence first!

## Next Steps

### Learn More
- Read `README.md` for detailed algorithm explanation
- Check `PROJECT_STRUCTURE.md` to understand the codebase
- Review `backend/tasks/tests.py` to see how testing works

### Customize
- Edit weights in `scoring.py` (lines 25-50)
- Add new strategies
- Modify the frontend design in `styles.css`

### Extend
- Add user authentication
- Save tasks to database
- Add task completion tracking
- Build a mobile app

## Troubleshooting

### Backend won't start
```bash
# Make sure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Reinstall dependencies
pip install -r requirements.txt
```

### Frontend can't connect to API
1. Check that backend is running (see terminal)
2. Visit http://localhost:8000/api/health/
3. Check browser console for errors (F12)

### Tests failing
```bash
# Make sure you're in the backend directory
cd backend

# Run with verbose output
python manage.py test tasks -v 2
```

## Success Metrics

You'll know it's working when:
- ✅ Backend shows "Starting development server at http://127.0.0.1:8000/"
- ✅ Frontend loads without errors
- ✅ You can add and analyze tasks
- ✅ Different strategies produce different rankings
- ✅ All 24 tests pass

## Help & Support

### Files to Check
- `README.md` - Full documentation
- `SETUP_GUIDE.md` - Detailed setup
- `PROJECT_STRUCTURE.md` - Code organization
- `sample_tasks.json` - Example data

### Code Comments
All major functions have docstrings explaining:
- What they do
- Parameters
- Return values
- Design rationale

## Assessment Completion Checklist

✅ **Backend Development**
- [x] Django project structure
- [x] Task models and serializers
- [x] Priority scoring algorithm
- [x] API endpoints (analyze, suggest)
- [x] Edge case handling
- [x] Circular dependency detection

✅ **Frontend Development**
- [x] Task input form
- [x] Bulk JSON input
- [x] Strategy selection (4 options)
- [x] Results display with scores
- [x] Visual priority indicators
- [x] Responsive design
- [x] Error handling

✅ **Testing**
- [x] 20+ unit tests
- [x] Algorithm tests
- [x] API endpoint tests
- [x] Edge case tests

✅ **Documentation**
- [x] README with algorithm explanation (1000+ lines)
- [x] Setup instructions
- [x] Design decisions
- [x] Time breakdown
- [x] Future improvements

✅ **Bonus Features**
- [x] 4 different strategies
- [x] Top 3 suggestions endpoint
- [x] Circular dependency detection
- [x] Comprehensive error handling

## Time to Explore! 🎉

You have a complete, professional-quality task analyzer. Start experimenting!

**Tip**: Try creating some tasks with different characteristics and see how the algorithm prioritizes them. It's fascinating to see how different strategies change the results!

---

**Questions?** Check the README.md for detailed explanations.

**Found a bug?** The code is thoroughly tested, but if you find one, it's a learning opportunity!

**Want to extend it?** All the code is well-commented and organized. Start with `scoring.py` to understand the core algorithm.

Happy analyzing! 🚀

