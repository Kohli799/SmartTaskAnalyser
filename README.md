this is my application
# 🎯 Smart Task Analyzer

An intelligent task management system that automatically scores and prioritizes tasks based on multiple factors including urgency, importance, effort, and dependencies.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Setup Instructions](#setup-instructions)
- [Algorithm Explanation](#algorithm-explanation)
- [Design Decisions](#design-decisions)
- [API Documentation](#api-documentation)
- [Frontend Features](#frontend-features)
- [Testing](#testing)
- [Time Breakdown](#time-breakdown)
- [Future Improvements](#future-improvements)

## 🌟 Overview

The Smart Task Analyzer is a full-stack application that helps users prioritize their tasks intelligently. It provides:

- **Multiple Scoring Strategies**: Choose from balanced, fastest-wins, high-impact, or deadline-driven approaches
- **Intelligent Scoring**: Considers urgency, importance, effort, and dependencies
- **Edge Case Handling**: Manages overdue tasks, circular dependencies, and invalid data
- **Visual Interface**: Clean, responsive UI with real-time analysis
- **Top Suggestions**: Get personalized recommendations for which tasks to tackle first

## ✨ Features

### Backend (Django + Python)
- RESTful API with Django REST Framework
- Advanced priority scoring algorithm
- Circular dependency detection
- Multiple scoring strategies (4 different approaches)
- Comprehensive error handling and validation
- 20+ unit tests covering algorithm and edge cases

### Frontend (HTML/CSS/JavaScript)
- Clean, modern, responsive design
- Individual task input form
- Bulk JSON input for multiple tasks
- Visual priority indicators (HIGH/MEDIUM/LOW)
- Score breakdowns (urgency, importance, effort, dependency)
- Strategy selection with real-time switching
- Loading states and error handling
- Top 3 task suggestions with reasoning

## 🚀 Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Backend Setup

1. **Navigate to the backend directory**:
   ```bash
   cd backend
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Start the development server**:
   ```bash
   python manage.py runserver
   ```

   The API will be available at `http://localhost:8000/api/`

### Frontend Setup

1. **Open the frontend**:
   - Simply open `frontend/index.html` in your web browser
   - Or use a local server:
     ```bash
     # Using Python
     cd frontend
     python -m http.server 8080
     
     # Then open http://localhost:8080 in your browser
     ```

2. **Ensure the backend is running**:
   - The frontend expects the API at `http://localhost:8000/api/`
   - If using a different port, update `API_BASE_URL` in `frontend/script.js`

### Verify Installation

1. **Check API health**:
   ```bash
   curl http://localhost:8000/api/health/
   ```
   
   Should return:
   ```json
   {
     "status": "healthy",
     "service": "Smart Task Analyzer API",
     "version": "1.0.0",
     "available_strategies": ["smart_balance", "fastest_wins", "high_impact", "deadline_driven"]
   }
   ```

2. **Open the frontend** and try adding a task

## 🧮 Algorithm Explanation

### Overview

The Smart Task Analyzer uses a **multi-factor weighted scoring system** to calculate task priority. Each task receives a score from 0-100 based on four key factors, with configurable weights depending on the selected strategy.

### Core Components

#### 1. Urgency Score (0-100)

Measures how soon a task is due. The algorithm uses a time-decay function that increases urgency as the deadline approaches.

**Logic**:
- **Overdue tasks**: Score ≥ 100 (increases with days overdue)
  - Formula: `100 + (days_overdue × 2)`
  - Ensures past-due tasks get immediate attention
  
- **Due today**: Score = 95
  - Maximum urgency for current-day tasks
  
- **Due within 3 days**: Score = 90-81
  - Linear decay: `90 - (days_until_due × 3)`
  
- **Due within 1 week**: Score = 80-72
  - Moderate urgency tier
  
- **Due within 2 weeks**: Score = 70-59
  - Medium-term planning range
  
- **Due within 1 month**: Score = 50-34
  - Lower urgency, longer-term tasks
  
- **Beyond 1 month**: Score = 40-20
  - Decreasing urgency with logarithmic decay
  - Formula: `max(20, 40 - ((days - 30) × 0.3))`

**Design Rationale**:
- Non-linear decay reflects human urgency perception
- Overdue tasks amplify to prevent neglect
- Provides clear differentiation between time ranges

#### 2. Importance Score (0-100)

Direct linear mapping of user-provided importance rating.

**Formula**: `(importance / 10) × 100`

**Categories**:
- 9-10: Critical
- 7-8: High
- 5-6: Medium
- 1-4: Low

**Design Rationale**:
- Simple, intuitive user input (1-10 scale)
- Direct user control over priority
- Easy to understand and predict

#### 3. Effort Score (0-100)

Rewards "quick wins" by giving higher scores to lower-effort tasks.

**Logic**:
- **≤1 hour**: Score = 100 (Maximum quick win)
- **≤2 hours**: Score = 90 (Quick win)
- **≤4 hours**: Score = 70 (Moderate)
- **≤8 hours**: Score = 50 (Standard task)
- **≤16 hours**: Score = 30 (Large task)
- **>16 hours**: Score decreases further (Very large project)

**Design Rationale**:
- Encourages momentum through quick wins
- Balances against tendency to defer large tasks
- Logarithmic scale handles wide range of estimates

#### 4. Dependency Score (0-100)

Prioritizes tasks that block other tasks (bottleneck identification).

**Logic**:
- **Blocks 0 tasks**: Score = 50 (Neutral)
- **Blocks 1 task**: Score = 70
- **Blocks 2 tasks**: Score = 85
- **Blocks 3+ tasks**: Score = 90-100 (Bottleneck)
  - Formula: `min(100, 90 + ((blocked_tasks - 2) × 5))`

**Design Rationale**:
- Critical path optimization
- Unblocks team/project progress
- Neutral score for independent tasks (doesn't penalize)

### Weighted Combination

The final priority score is calculated as:

```
priority_score = (
    urgency_score × w_urgency +
    importance_score × w_importance +
    effort_score × w_effort +
    dependency_score × w_dependency
)
```

### Strategy Weights

#### Smart Balance (Default)
```
Urgency:      35%
Importance:   30%
Effort:       15%
Dependency:   20%
```
Balanced consideration of all factors. Best for general use.

#### Fastest Wins
```
Urgency:      20%
Importance:   20%
Effort:       45%  ← Emphasis
Dependency:   15%
```
Prioritizes quick, easy tasks to build momentum.

#### High Impact
```
Urgency:      15%
Importance:   55%  ← Emphasis
Effort:       10%
Dependency:   20%
```
Focuses on importance regardless of effort or deadline.

#### Deadline Driven
```
Urgency:      60%  ← Emphasis
Importance:   20%
Effort:       5%
Dependency:   15%
```
Prioritizes based on due dates above all else.

### Edge Case Handling

#### 1. Circular Dependencies
- **Detection**: Depth-First Search (DFS) algorithm
- **Action**: Warns user, continues scoring
- **Impact**: Tasks in cycles still receive scores based on other factors

#### 2. Missing Data
- **Validation**: Serializers check required fields
- **Action**: Skips invalid tasks, reports errors
- **Impact**: Valid tasks proceed, errors listed in metadata

#### 3. Invalid Dependencies
- **Self-reference**: Task depending on itself
- **Non-existent**: Task depending on non-existent ID
- **Action**: Ignored during scoring, no crash

#### 4. Extreme Values
- **Very overdue**: Capped scoring prevents overflow
- **Huge effort estimates**: Logarithmic scaling prevents extreme penalties
- **Future dates**: Minimum urgency floor (20) prevents zero scores

## 🎨 Design Decisions

### 1. Stateless API Design

**Decision**: Tasks are not persisted to database by default.

**Rationale**:
- Assignment focuses on algorithm, not data management
- Reduces complexity for evaluation
- Allows testing without authentication
- Easy to add persistence layer later

**Trade-off**: No task history or user accounts, but simpler implementation.

### 2. Configurable Strategy Weights

**Decision**: Four pre-configured strategies rather than custom weight input.

**Rationale**:
- Better UX than numeric sliders
- Clear mental models for each strategy
- Prevents invalid weight combinations
- Easy to understand and choose

**Trade-off**: Less flexibility, but much better usability.

### 3. Client-Side State Management

**Decision**: Tasks stored in JavaScript state, not localStorage.

**Rationale**:
- Simpler implementation
- Fresh start each session
- No privacy concerns
- Consistent with stateless backend

**Trade-off**: Tasks lost on refresh, but intentional for this use case.

### 4. Separate Urgency from Importance

**Decision**: Urgency (time-based) and Importance (user-defined) are distinct factors.

**Rationale**:
- Eisenhower Matrix principle (urgent ≠ important)
- Prevents always prioritizing deadlines
- Allows for important but not urgent tasks
- More nuanced decision-making

**Trade-off**: More complex algorithm, but much better results.

### 5. Dependency Scoring (Blocking vs. Blocked)

**Decision**: Score tasks by how many they block, not by dependencies they have.

**Rationale**:
- Critical path optimization
- Unblocks progress for others
- Prevents bottlenecks
- Aligns with team productivity

**Trade-off**: Tasks with many dependencies don't get deprioritized, but that's intentional (they might still be urgent/important).

### 6. Non-linear Urgency Scaling

**Decision**: Different urgency decay rates for different time ranges.

**Rationale**:
- Matches human perception of time
- Clear urgency tiers (this week, this month, etc.)
- Prevents all future tasks from bunching at low scores
- Overdue amplification ensures attention

**Trade-off**: More complex than linear, but much more intuitive.

### 7. Vanilla JavaScript (No Framework)

**Decision**: Pure JavaScript without React/Vue/Angular.

**Rationale**:
- Assessment requirement
- Demonstrates core JavaScript skills
- Faster initial load
- No build process needed

**Trade-off**: More verbose code, but shows fundamentals.

## 📚 API Documentation

### Base URL
```
http://localhost:8000/api/
```

### Endpoints

#### 1. Analyze Tasks
```http
POST /api/tasks/analyze/
```

**Request Body**:
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": []
    }
  ],
  "strategy": "smart_balance"
}
```

**Response**:
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": [],
      "priority_score": 78.5,
      "priority_level": "HIGH",
      "explanation": "Due in 5 days - Very Urgent | Importance: 8/10 (High) | 3.0h - Moderate",
      "urgency_score": 87.0,
      "importance_score": 80.0,
      "effort_score": 70.0,
      "dependency_score": 50.0
    }
  ],
  "metadata": {
    "total_tasks": 1,
    "strategy_used": "smart_balance",
    "warnings": [],
    "errors": []
  }
}
```

#### 2. Get Suggestions
```http
POST /api/tasks/suggest/
```

**Request Body**:
```json
{
  "tasks": [ /* array of tasks */ ],
  "strategy": "smart_balance",
  "count": 3
}
```

**Response**:
```json
{
  "suggestions": [
    {
      "task": { /* full task with scores */ },
      "reason": "⚠️ Extremely urgent or overdue, ⭐ High importance",
      "recommendation_rank": 1
    }
  ],
  "metadata": { /* same as analyze */ },
  "message": "Based on smart_balance strategy, here are your top 3 recommended tasks"
}
```

#### 3. Health Check
```http
GET /api/health/
```

**Response**:
```json
{
  "status": "healthy",
  "service": "Smart Task Analyzer API",
  "version": "1.0.0",
  "available_strategies": [
    "smart_balance",
    "fastest_wins",
    "high_impact",
    "deadline_driven"
  ]
}
```

### Error Responses

All endpoints return appropriate HTTP status codes:
- `200 OK`: Success
- `400 Bad Request`: Invalid input
- `500 Internal Server Error`: Server error

Error format:
```json
{
  "error": "Error type",
  "message": "Detailed error message"
}
```

## 🎨 Frontend Features

### 1. Task Input
- **Individual form**: Add tasks one at a time with validation
- **Bulk JSON**: Paste JSON array for multiple tasks
- **Real-time validation**: Immediate feedback on input
- **Task preview**: See all added tasks before analysis

### 2. Strategy Selection
- **4 visual cards**: Choose your prioritization approach
- **Clear descriptions**: Understand each strategy
- **Easy switching**: Change strategies and re-analyze

### 3. Results Display
- **Priority badges**: Color-coded HIGH/MEDIUM/LOW
- **Score breakdown**: See individual factor scores
- **Explanations**: Understand why each task scored as it did
- **Sorted list**: Tasks ordered by priority

### 4. Suggestions
- **Top 3 recommendations**: What to work on today
- **Reasoning**: Why each task was suggested
- **Quick decision**: Clear action items

### 5. Responsive Design
- **Mobile-friendly**: Works on all screen sizes
- **Modern UI**: Clean, professional appearance
- **Smooth animations**: Polished user experience

## 🧪 Testing

### Run Unit Tests

```bash
cd backend
python manage.py test tasks
```

### Test Coverage

The test suite includes **20+ tests** covering:

#### Algorithm Tests
- ✅ Urgency calculation (overdue, today, future)
- ✅ Importance normalization
- ✅ Effort scoring (quick wins, large tasks)
- ✅ Dependency scoring (blocking tasks)
- ✅ Circular dependency detection
- ✅ Overall score calculation
- ✅ Priority level assignment
- ✅ All four strategies

#### API Tests
- ✅ Analyze endpoint (success, validation)
- ✅ Suggest endpoint (success, validation)
- ✅ Health check endpoint
- ✅ Strategy parameter handling
- ✅ Error responses

#### Edge Case Tests
- ✅ Empty task lists
- ✅ Missing required fields
- ✅ Self-referencing dependencies
- ✅ Non-existent dependencies
- ✅ Extreme overdue dates
- ✅ Extreme effort estimates
- ✅ Complex dependency chains
- ✅ Multiple circular dependencies

### Sample Test Output

```
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
........................
----------------------------------------------------------------------
Ran 24 tests in 0.234s

OK
Destroying test database for alias 'default'...
```

## ⏱️ Time Breakdown

Approximate time spent on each section:

| Section | Time | Notes |
|---------|------|-------|
| **Backend Setup** | 30 min | Django project structure, settings, apps |
| **Models & Serializers** | 30 min | Task model, validation, serializers |
| **Scoring Algorithm** | 90 min | Core algorithm, edge cases, strategies |
| **API Endpoints** | 45 min | Views, URL routing, error handling |
| **Unit Tests** | 60 min | Comprehensive test suite (20+ tests) |
| **Frontend HTML** | 45 min | Structure, forms, tabs, responsive layout |
| **Frontend CSS** | 60 min | Modern styling, animations, responsive design |
| **Frontend JavaScript** | 75 min | State management, API calls, UI updates |
| **Integration Testing** | 30 min | End-to-end testing, bug fixes |
| **Documentation** | 45 min | README, code comments, docstrings |
| **Total** | **~8 hours** | |

### Development Approach

1. **Algorithm First**: Spent time designing scoring logic on paper
2. **Test-Driven**: Wrote tests alongside implementation
3. **Iterative Refinement**: Multiple passes on algorithm weights
4. **User Experience**: Focused on intuitive, clean interface

## 🚀 Future Improvements

Given more time, I would implement:

### High Priority

1. **Persistent Storage**
   - User authentication
   - Save tasks to database
   - Task history and analytics

2. **Advanced Dependency Visualization**
   - Interactive dependency graph
   - Visual circular dependency highlighting
   - Critical path visualization

3. **Custom Strategy Builder**
   - User-defined weight sliders
   - Save custom strategies
   - Compare strategy results side-by-side

4. **Date Intelligence**
   - Weekend/holiday awareness
   - Working hours consideration
   - Time zone support

### Medium Priority

5. **Eisenhower Matrix View**
   - 2D grid (Urgent vs. Important)
   - Drag-and-drop interface
   - Visual quadrant analysis

6. **Task Relationships**
   - Subtasks and parent tasks
   - Task grouping by project
   - Bulk operations

7. **Analytics Dashboard**
   - Completion rate tracking
   - Time estimation accuracy
   - Productivity insights

8. **Machine Learning**
   - Learn from user choices
   - Personalized weight adjustments
   - Predict task completion time

### Low Priority

9. **Collaboration Features**
   - Team task sharing
   - Assignment to team members
   - Comments and discussions

10. **Integrations**
    - Calendar sync (Google, Outlook)
    - Project management tools (Jira, Trello)
    - Notifications (email, Slack)

11. **Mobile App**
    - Native iOS/Android apps
    - Offline support
    - Push notifications

12. **Accessibility**
    - Screen reader support
    - Keyboard navigation
    - High contrast mode

## 📝 Notes

### Assumptions Made

1. **Time Zone**: All dates use UTC (acceptable for local use)
2. **Single User**: No multi-user considerations
3. **English Only**: No internationalization
4. **Modern Browsers**: Assumes ES6+ support
5. **Local Deployment**: Not production-ready (security, scaling)

### Known Limitations

1. **No Persistence**: Tasks lost on page refresh
2. **No Authentication**: Anyone can access API
3. **No Rate Limiting**: Could be abused
4. **Client-Side Only Validation**: Backend validation should be stricter
5. **SQLite Database**: Not suitable for production scale

### Code Quality Notes

- **Clean Code**: Meaningful variable names, clear function purposes
- **Comments**: Docstrings and inline comments for complex logic
- **Error Handling**: Try-catch blocks, user-friendly messages
- **Validation**: Input validation on both frontend and backend
- **Separation of Concerns**: Algorithm, API, and UI are distinct modules

## 📄 License

This project was created as a technical assessment for a Software Development Intern position.

## 🤝 Contact

For questions or feedback about this implementation, please refer to the assessment submission guidelines.

---

**Built with**: Python, Django, Django REST Framework, HTML5, CSS3, JavaScript (ES6+)

**Assessment Completed**: November 2025

