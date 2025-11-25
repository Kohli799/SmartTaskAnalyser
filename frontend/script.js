/**
 * Smart Task Analyzer - Frontend JavaScript
 * Handles all user interactions, API calls, and UI updates
 */

// Configuration
const API_BASE_URL = 'http://localhost:8000/api';

// State Management
const state = {
    tasks: [],
    currentStrategy: 'smart_balance',
    taskIdCounter: 1
};

// ===== DOM Elements =====
const elements = {
    // Form elements
    taskForm: document.getElementById('task-form'),
    taskTitle: document.getElementById('task-title'),
    taskDueDate: document.getElementById('task-due-date'),
    taskHours: document.getElementById('task-hours'),
    taskImportance: document.getElementById('task-importance'),
    taskDependencies: document.getElementById('task-dependencies'),
    importanceIndicator: document.getElementById('importance-indicator'),
    
    // Tab elements
    tabButtons: document.querySelectorAll('.tab-button'),
    formTab: document.getElementById('form-tab'),
    bulkTab: document.getElementById('bulk-tab'),
    
    // Task list preview
    previewTasks: document.getElementById('preview-tasks'),
    taskCount: document.getElementById('task-count'),
    clearTasksBtn: document.getElementById('clear-tasks-btn'),
    
    // Bulk input
    bulkJson: document.getElementById('bulk-json'),
    loadBulkBtn: document.getElementById('load-bulk-btn'),
    
    // Strategy selection
    strategyRadios: document.querySelectorAll('input[name="strategy"]'),
    
    // Action buttons
    analyzeBtn: document.getElementById('analyze-btn'),
    getSuggestionsBtn: document.getElementById('get-suggestions-btn'),
    
    // Output elements
    loadingState: document.getElementById('loading-state'),
    errorState: document.getElementById('error-state'),
    errorMessage: document.getElementById('error-message'),
    emptyState: document.getElementById('empty-state'),
    resultsContainer: document.getElementById('results-container'),
    metadataSection: document.getElementById('metadata-section'),
    taskResults: document.getElementById('task-results'),
    suggestionsContainer: document.getElementById('suggestions-container'),
    suggestionsList: document.getElementById('suggestions-list')
};

// ===== Initialization =====
function init() {
    setupEventListeners();
    updateTaskCount();
    setDefaultDueDate();
}

function setupEventListeners() {
    // Tab switching
    elements.tabButtons.forEach(button => {
        button.addEventListener('click', () => switchTab(button.dataset.tab));
    });
    
    // Form submission
    elements.taskForm.addEventListener('submit', handleTaskFormSubmit);
    
    // Importance indicator
    elements.taskImportance.addEventListener('input', updateImportanceIndicator);
    
    // Clear tasks
    elements.clearTasksBtn.addEventListener('click', clearAllTasks);
    
    // Bulk input
    elements.loadBulkBtn.addEventListener('click', loadBulkTasks);
    
    // Strategy selection
    elements.strategyRadios.forEach(radio => {
        radio.addEventListener('change', (e) => {
            state.currentStrategy = e.target.value;
        });
    });
    
    // Analyze tasks
    elements.analyzeBtn.addEventListener('click', analyzeTasks);
    
    // Get suggestions
    elements.getSuggestionsBtn.addEventListener('click', getSuggestions);
}

function setDefaultDueDate() {
    // Set default due date to 7 days from today
    const today = new Date();
    today.setDate(today.getDate() + 7);
    elements.taskDueDate.value = today.toISOString().split('T')[0];
}

// ===== Tab Management =====
function switchTab(tabName) {
    elements.tabButtons.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    
    elements.formTab.classList.toggle('active', tabName === 'form');
    elements.bulkTab.classList.toggle('active', tabName === 'bulk');
}

// ===== Task Form Handling =====
function handleTaskFormSubmit(e) {
    e.preventDefault();
    
    // Parse dependencies
    const dependenciesStr = elements.taskDependencies.value.trim();
    const dependencies = dependenciesStr
        ? dependenciesStr.split(',').map(id => parseInt(id.trim())).filter(id => !isNaN(id))
        : [];
    
    // Create task object
    const task = {
        id: state.taskIdCounter++,
        title: elements.taskTitle.value.trim(),
        due_date: elements.taskDueDate.value,
        estimated_hours: parseFloat(elements.taskHours.value),
        importance: parseInt(elements.taskImportance.value),
        dependencies: dependencies
    };
    
    // Add to state
    state.tasks.push(task);
    
    // Update UI
    updateTaskPreview();
    updateTaskCount();
    
    // Reset form
    elements.taskForm.reset();
    setDefaultDueDate();
    elements.importanceIndicator.classList.remove('visible');
    
    // Show success message (optional)
    showTemporaryMessage('Task added successfully!', 'success');
}

function updateImportanceIndicator() {
    const value = elements.taskImportance.value;
    if (value) {
        elements.importanceIndicator.classList.add('visible');
    } else {
        elements.importanceIndicator.classList.remove('visible');
    }
}

function updateTaskPreview() {
    if (state.tasks.length === 0) {
        elements.previewTasks.innerHTML = '<p style="color: #6B7280; font-size: 0.875rem;">No tasks added yet</p>';
        return;
    }
    
    elements.previewTasks.innerHTML = state.tasks.map(task => `
        <div class="preview-task">
            <div class="preview-task-info">
                <h4>${escapeHtml(task.title)}</h4>
                <div class="preview-task-meta">
                    📅 ${task.due_date} | ⏱️ ${task.estimated_hours}h | ⭐ ${task.importance}/10
                    ${task.dependencies.length > 0 ? ` | 🔗 Depends on: ${task.dependencies.join(', ')}` : ''}
                </div>
            </div>
            <button class="preview-task-remove" onclick="removeTask(${task.id})">
                Remove
            </button>
        </div>
    `).join('');
}

function updateTaskCount() {
    elements.taskCount.textContent = state.tasks.length;
    elements.analyzeBtn.disabled = state.tasks.length === 0;
}

function removeTask(taskId) {
    state.tasks = state.tasks.filter(task => task.id !== taskId);
    updateTaskPreview();
    updateTaskCount();
}

function clearAllTasks() {
    if (state.tasks.length === 0) return;
    
    if (confirm('Are you sure you want to clear all tasks?')) {
        state.tasks = [];
        updateTaskPreview();
        updateTaskCount();
        showTemporaryMessage('All tasks cleared', 'info');
    }
}

// ===== Bulk Input Handling =====
function loadBulkTasks() {
    const jsonStr = elements.bulkJson.value.trim();
    
    if (!jsonStr) {
        showError('Please paste JSON data');
        return;
    }
    
    try {
        const tasks = JSON.parse(jsonStr);
        
        if (!Array.isArray(tasks)) {
            throw new Error('JSON must be an array of tasks');
        }
        
        // Validate basic structure
        const validTasks = tasks.filter(task => {
            return task.title && task.due_date && task.estimated_hours && task.importance;
        });
        
        if (validTasks.length === 0) {
            throw new Error('No valid tasks found in JSON');
        }
        
        // Ensure each task has an ID
        validTasks.forEach((task, index) => {
            if (!task.id) {
                task.id = state.taskIdCounter++;
            } else {
                state.taskIdCounter = Math.max(state.taskIdCounter, task.id + 1);
            }
            if (!task.dependencies) {
                task.dependencies = [];
            }
        });
        
        // Add to state
        state.tasks = [...state.tasks, ...validTasks];
        
        // Update UI
        updateTaskPreview();
        updateTaskCount();
        
        // Switch to form tab to show preview
        switchTab('form');
        
        // Clear bulk input
        elements.bulkJson.value = '';
        
        showTemporaryMessage(`${validTasks.length} task(s) loaded successfully!`, 'success');
        
    } catch (error) {
        showError(`Failed to parse JSON: ${error.message}`);
    }
}

// ===== API Calls =====
async function analyzeTasks() {
    if (state.tasks.length === 0) {
        showError('Please add at least one task');
        return;
    }
    
    // Show loading state
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/tasks/analyze/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                tasks: state.tasks,
                strategy: state.currentStrategy
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.message || errorData.error || 'Failed to analyze tasks');
        }
        
        const data = await response.json();
        displayResults(data);
        
    } catch (error) {
        showError(`Error analyzing tasks: ${error.message}. Make sure the Django server is running on ${API_BASE_URL}`);
    }
}

async function getSuggestions() {
    if (state.tasks.length === 0) {
        showError('Please add at least one task');
        return;
    }
    
    // Show loading state
    showLoading();
    
    try {
        const response = await fetch(`${API_BASE_URL}/tasks/suggest/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                tasks: state.tasks,
                strategy: state.currentStrategy,
                count: 3
            })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.message || errorData.error || 'Failed to get suggestions');
        }
        
        const data = await response.json();
        displaySuggestions(data);
        
    } catch (error) {
        showError(`Error getting suggestions: ${error.message}. Make sure the Django server is running on ${API_BASE_URL}`);
    }
}

// ===== Display Results =====
function displayResults(data) {
    // Hide loading and empty states
    elements.loadingState.style.display = 'none';
    elements.errorState.style.display = 'none';
    elements.emptyState.style.display = 'none';
    elements.suggestionsContainer.style.display = 'none';
    
    // Show results
    elements.resultsContainer.style.display = 'block';
    
    // Display metadata
    displayMetadata(data.metadata);
    
    // Display tasks
    displayTaskResults(data.tasks);
}

function displayMetadata(metadata) {
    const strategyNames = {
        'smart_balance': '⚖️ Smart Balance',
        'fastest_wins': '⚡ Fastest Wins',
        'high_impact': '⭐ High Impact',
        'deadline_driven': '📅 Deadline Driven'
    };
    
    let html = `
        <div class="metadata-item">
            <span class="metadata-label">Total Tasks Analyzed:</span>
            <strong>${metadata.total_tasks}</strong>
        </div>
        <div class="metadata-item">
            <span class="metadata-label">Strategy Used:</span>
            <strong>${strategyNames[metadata.strategy_used] || metadata.strategy_used}</strong>
        </div>
    `;
    
    // Display warnings
    if (metadata.warnings && metadata.warnings.length > 0) {
        html += '<div class="warning-box">';
        html += '<strong>⚠️ Warnings:</strong><ul style="margin: 0.5rem 0 0 1.5rem;">';
        metadata.warnings.forEach(warning => {
            html += `<li>${escapeHtml(warning)}</li>`;
        });
        html += '</ul></div>';
    }
    
    // Display errors
    if (metadata.errors && metadata.errors.length > 0) {
        html += '<div class="error-box">';
        html += '<strong>❌ Errors:</strong><ul style="margin: 0.5rem 0 0 1.5rem;">';
        metadata.errors.forEach(error => {
            html += `<li>${escapeHtml(error)}</li>`;
        });
        html += '</ul></div>';
    }
    
    // Display circular dependencies
    if (metadata.circular_dependencies && metadata.circular_dependencies.length > 0) {
        html += '<div class="warning-box">';
        html += '<strong>🔄 Circular Dependencies Detected:</strong>';
        metadata.circular_dependencies.forEach(cycle => {
            html += `<div style="margin-top: 0.5rem;">Tasks: ${cycle.join(' → ')}</div>`;
        });
        html += '</div>';
    }
    
    elements.metadataSection.innerHTML = html;
}

function displayTaskResults(tasks) {
    if (tasks.length === 0) {
        elements.taskResults.innerHTML = '<p style="text-align: center; color: #6B7280;">No tasks to display</p>';
        return;
    }
    
    elements.taskResults.innerHTML = tasks.map((task, index) => `
        <div class="task-card priority-${task.priority_level}">
            <div class="task-header">
                <div class="task-title-section">
                    <div class="task-title">${index + 1}. ${escapeHtml(task.title)}</div>
                    <div class="task-meta">
                        <div class="task-meta-item">📅 ${task.due_date}</div>
                        <div class="task-meta-item">⏱️ ${task.estimated_hours}h</div>
                        <div class="task-meta-item">⭐ ${task.importance}/10</div>
                        ${task.dependencies.length > 0 ? `<div class="task-meta-item">🔗 Depends on: ${task.dependencies.join(', ')}</div>` : ''}
                    </div>
                </div>
                <div class="priority-badge ${task.priority_level}">
                    <div class="priority-score">${task.priority_score}</div>
                    <div>${task.priority_level}</div>
                </div>
            </div>
            
            <div class="task-explanation">
                💡 ${escapeHtml(task.explanation)}
            </div>
            
            <div class="task-scores">
                <div class="score-item">
                    <div class="score-label">Urgency</div>
                    <div class="score-value">${task.urgency_score}</div>
                </div>
                <div class="score-item">
                    <div class="score-label">Importance</div>
                    <div class="score-value">${task.importance_score}</div>
                </div>
                <div class="score-item">
                    <div class="score-label">Effort</div>
                    <div class="score-value">${task.effort_score}</div>
                </div>
                <div class="score-item">
                    <div class="score-label">Dependency</div>
                    <div class="score-value">${task.dependency_score}</div>
                </div>
            </div>
        </div>
    `).join('');
}

function displaySuggestions(data) {
    // Hide loading and empty states
    elements.loadingState.style.display = 'none';
    elements.errorState.style.display = 'none';
    elements.emptyState.style.display = 'none';
    elements.resultsContainer.style.display = 'none';
    
    // Show suggestions
    elements.suggestionsContainer.style.display = 'block';
    
    if (data.suggestions.length === 0) {
        elements.suggestionsList.innerHTML = '<p style="text-align: center; color: #6B7280;">No suggestions available</p>';
        return;
    }
    
    elements.suggestionsList.innerHTML = data.suggestions.map(suggestion => {
        const task = suggestion.task;
        return `
            <div class="suggestion-card">
                <div class="suggestion-rank">${suggestion.recommendation_rank}</div>
                
                <div class="task-title">${escapeHtml(task.title)}</div>
                
                <div class="suggestion-reason">
                    <strong>Why this task?</strong> ${escapeHtml(suggestion.reason)}
                </div>
                
                <div class="task-meta" style="margin-bottom: 1rem;">
                    <div class="task-meta-item">📅 ${task.due_date}</div>
                    <div class="task-meta-item">⏱️ ${task.estimated_hours}h</div>
                    <div class="task-meta-item">⭐ ${task.importance}/10</div>
                </div>
                
                <div class="priority-badge ${task.priority_level}" style="display: inline-flex;">
                    <div class="priority-score">${task.priority_score}</div>
                    <div>${task.priority_level}</div>
                </div>
                
                <div class="task-explanation" style="margin-top: 1rem;">
                    ${escapeHtml(task.explanation)}
                </div>
            </div>
        `;
    }).join('');
    
    // Also display metadata if available
    if (data.metadata) {
        const metadataHtml = `
            <div style="text-align: center; margin-top: 1rem; padding: 1rem; background: white; border-radius: 0.5rem;">
                <p style="color: #6B7280; font-size: 0.875rem;">${escapeHtml(data.message)}</p>
            </div>
        `;
        elements.suggestionsList.innerHTML += metadataHtml;
    }
}

// ===== UI State Management =====
function showLoading() {
    elements.loadingState.style.display = 'block';
    elements.errorState.style.display = 'none';
    elements.emptyState.style.display = 'none';
    elements.resultsContainer.style.display = 'none';
    elements.suggestionsContainer.style.display = 'none';
}

function showError(message) {
    elements.loadingState.style.display = 'none';
    elements.emptyState.style.display = 'none';
    elements.resultsContainer.style.display = 'none';
    elements.suggestionsContainer.style.display = 'none';
    
    elements.errorState.style.display = 'block';
    elements.errorMessage.textContent = message;
}

function showTemporaryMessage(message, type = 'info') {
    // Create temporary message element
    const messageEl = document.createElement('div');
    messageEl.style.cssText = `
        position: fixed;
        top: 2rem;
        right: 2rem;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#10B981' : type === 'error' ? '#EF4444' : '#3B82F6'};
        color: white;
        border-radius: 0.5rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        z-index: 1000;
        animation: fadeIn 0.3s ease-out;
    `;
    messageEl.textContent = message;
    
    document.body.appendChild(messageEl);
    
    // Remove after 3 seconds
    setTimeout(() => {
        messageEl.style.animation = 'fadeOut 0.3s ease-out';
        setTimeout(() => messageEl.remove(), 300);
    }, 3000);
}

// ===== Utility Functions =====
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Make removeTask globally accessible
window.removeTask = removeTask;

// Initialize app when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}

