"""
Smart Task Priority Scoring Algorithm

This module implements the core algorithm for calculating task priority scores
based on multiple factors: urgency, importance, effort, and dependencies.

Algorithm Design Philosophy:
- Balanced approach considering all factors
- Configurable weights for different strategies
- Robust handling of edge cases
- Clear explanations for scoring decisions
"""

from datetime import date, timedelta
from typing import List, Dict, Tuple, Set
import math


class CircularDependencyError(Exception):
    """Raised when circular dependencies are detected in task graph."""
    pass


class TaskPriorityScorer:
    """
    Calculates priority scores for tasks using a multi-factor algorithm.
    
    The algorithm considers:
    1. Urgency: Days until due (or overdue)
    2. Importance: User-assigned rating (1-10)
    3. Effort: Estimated hours (lower = higher score for quick wins)
    4. Dependencies: Number of tasks blocked by this task
    """
    
    # Default weights for balanced scoring
    DEFAULT_WEIGHTS = {
        'urgency': 0.35,
        'importance': 0.30,
        'effort': 0.15,
        'dependency': 0.20
    }
    
    # Strategy-specific weight configurations
    STRATEGIES = {
        'smart_balance': DEFAULT_WEIGHTS,
        'fastest_wins': {
            'urgency': 0.20,
            'importance': 0.20,
            'effort': 0.45,
            'dependency': 0.15
        },
        'high_impact': {
            'urgency': 0.15,
            'importance': 0.55,
            'effort': 0.10,
            'dependency': 0.20
        },
        'deadline_driven': {
            'urgency': 0.60,
            'importance': 0.20,
            'effort': 0.05,
            'dependency': 0.15
        }
    }
    
    def __init__(self, strategy: str = 'smart_balance'):
        """
        Initialize the scorer with a specific strategy.
        
        Args:
            strategy: One of 'smart_balance', 'fastest_wins', 'high_impact', 'deadline_driven'
        """
        if strategy not in self.STRATEGIES:
            strategy = 'smart_balance'
        self.weights = self.STRATEGIES[strategy]
        self.strategy = strategy
    
    def calculate_urgency_score(self, due_date: date) -> Tuple[float, str]:
        """
        Calculate urgency score based on due date.
        
        Returns a score from 0-100 and an explanation.
        
        Logic:
        - Overdue tasks: 100 (maximum urgency)
        - Due today: 95
        - Due within 1 week: 80-90 (decreasing)
        - Due within 2 weeks: 60-80
        - Due within 1 month: 40-60
        - Due beyond 1 month: 20-40 (decreasing)
        """
        today = date.today()
        days_until_due = (due_date - today).days
        
        if days_until_due < 0:
            # Overdue - critical priority
            days_overdue = abs(days_until_due)
            score = min(100, 100 + days_overdue * 2)  # Increases with overdue days
            explanation = f"OVERDUE by {days_overdue} day(s)"
        elif days_until_due == 0:
            score = 95
            explanation = "Due TODAY"
        elif days_until_due <= 3:
            score = 90 - (days_until_due * 3)
            explanation = f"Due in {days_until_due} day(s) - Very Urgent"
        elif days_until_due <= 7:
            score = 80 - ((days_until_due - 3) * 2)
            explanation = f"Due this week ({days_until_due} days)"
        elif days_until_due <= 14:
            score = 70 - ((days_until_due - 7) * 1.5)
            explanation = f"Due in {days_until_due} days"
        elif days_until_due <= 30:
            score = 50 - ((days_until_due - 14) * 1)
            explanation = f"Due in {days_until_due} days"
        else:
            # Further out - less urgent
            score = max(20, 40 - ((days_until_due - 30) * 0.3))
            explanation = f"Due in {days_until_due} days - Long term"
        
        return max(0, min(100, score)), explanation
    
    def calculate_importance_score(self, importance: int) -> Tuple[float, str]:
        """
        Normalize importance rating (1-10) to 0-100 scale.
        
        Args:
            importance: User-provided importance rating (1-10)
        
        Returns:
            Tuple of (score, explanation)
        """
        score = (importance / 10) * 100
        
        if importance >= 9:
            level = "Critical"
        elif importance >= 7:
            level = "High"
        elif importance >= 5:
            level = "Medium"
        else:
            level = "Low"
        
        explanation = f"Importance: {importance}/10 ({level})"
        return score, explanation
    
    def calculate_effort_score(self, estimated_hours: float) -> Tuple[float, str]:
        """
        Calculate effort score - lower effort = higher score (quick wins).
        
        Uses logarithmic scaling to handle wide range of effort estimates.
        
        Args:
            estimated_hours: Estimated hours to complete
        
        Returns:
            Tuple of (score, explanation)
        """
        # Quick wins: < 2 hours
        # Medium: 2-8 hours
        # Large: > 8 hours
        
        if estimated_hours <= 1:
            score = 100
            explanation = f"{estimated_hours}h - Quick Win"
        elif estimated_hours <= 2:
            score = 90
            explanation = f"{estimated_hours}h - Quick Win"
        elif estimated_hours <= 4:
            score = 70
            explanation = f"{estimated_hours}h - Moderate"
        elif estimated_hours <= 8:
            score = 50
            explanation = f"{estimated_hours}h - Moderate"
        elif estimated_hours <= 16:
            score = 30
            explanation = f"{estimated_hours}h - Large Task"
        else:
            score = max(10, 30 - (estimated_hours - 16) * 0.5)
            explanation = f"{estimated_hours}h - Very Large Task"
        
        return max(0, min(100, score)), explanation
    
    def calculate_dependency_score(
        self, 
        task_id: int, 
        all_tasks: List[Dict],
        dependency_map: Dict[int, List[int]]
    ) -> Tuple[float, str]:
        """
        Calculate dependency score based on how many tasks are blocked by this task.
        
        A task that blocks many other tasks should have higher priority.
        
        Args:
            task_id: ID of the current task
            all_tasks: List of all tasks
            dependency_map: Map of task_id -> list of task IDs it depends on
        
        Returns:
            Tuple of (score, explanation)
        """
        # Count how many tasks depend on this one (are blocked by this task)
        blocked_tasks = 0
        for other_task_id, dependencies in dependency_map.items():
            if task_id in dependencies:
                blocked_tasks += 1
        
        # Score based on number of blocked tasks
        if blocked_tasks == 0:
            score = 50  # Neutral score
            explanation = "No tasks blocked"
        elif blocked_tasks == 1:
            score = 70
            explanation = f"Blocks {blocked_tasks} task"
        elif blocked_tasks == 2:
            score = 85
            explanation = f"Blocks {blocked_tasks} tasks"
        else:
            score = min(100, 90 + (blocked_tasks - 2) * 5)
            explanation = f"Blocks {blocked_tasks} tasks - Bottleneck"
        
        return score, explanation
    
    def detect_circular_dependencies(
        self, 
        dependency_map: Dict[int, List[int]]
    ) -> List[List[int]]:
        """
        Detect circular dependencies in the task graph using DFS.
        
        Args:
            dependency_map: Map of task_id -> list of task IDs it depends on
        
        Returns:
            List of cycles found (each cycle is a list of task IDs)
        """
        cycles = []
        visited = set()
        rec_stack = set()
        
        def dfs(node: int, path: List[int]) -> bool:
            """DFS helper to detect cycles."""
            visited.add(node)
            rec_stack.add(node)
            path.append(node)
            
            for neighbor in dependency_map.get(node, []):
                if neighbor not in visited:
                    if dfs(neighbor, path.copy()):
                        return True
                elif neighbor in rec_stack:
                    # Found a cycle
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    cycles.append(cycle)
                    return True
            
            rec_stack.remove(node)
            return False
        
        for task_id in dependency_map.keys():
            if task_id not in visited:
                dfs(task_id, [])
        
        return cycles
    
    def calculate_priority_score(
        self, 
        task: Dict,
        all_tasks: List[Dict],
        dependency_map: Dict[int, List[int]]
    ) -> Dict:
        """
        Calculate the overall priority score for a task.
        
        Args:
            task: Task dictionary with all required fields
            all_tasks: List of all tasks (for dependency calculation)
            dependency_map: Map of task_id -> dependencies
        
        Returns:
            Dictionary with score breakdown and explanation
        """
        task_id = task.get('id', hash(task['title']))  # Use hash if no ID
        
        # Calculate individual component scores
        urgency_score, urgency_exp = self.calculate_urgency_score(task['due_date'])
        importance_score, importance_exp = self.calculate_importance_score(task['importance'])
        effort_score, effort_exp = self.calculate_effort_score(task['estimated_hours'])
        dependency_score, dependency_exp = self.calculate_dependency_score(
            task_id, all_tasks, dependency_map
        )
        
        # Calculate weighted overall score
        overall_score = (
            urgency_score * self.weights['urgency'] +
            importance_score * self.weights['importance'] +
            effort_score * self.weights['effort'] +
            dependency_score * self.weights['dependency']
        )
        
        # Determine priority level
        if overall_score >= 75:
            priority_level = "HIGH"
        elif overall_score >= 50:
            priority_level = "MEDIUM"
        else:
            priority_level = "LOW"
        
        # Build explanation
        explanation_parts = [urgency_exp, importance_exp, effort_exp]
        if dependency_score != 50:  # Only mention if relevant
            explanation_parts.append(dependency_exp)
        
        explanation = " | ".join(explanation_parts)
        
        return {
            'priority_score': round(overall_score, 2),
            'priority_level': priority_level,
            'urgency_score': round(urgency_score, 2),
            'importance_score': round(importance_score, 2),
            'effort_score': round(effort_score, 2),
            'dependency_score': round(dependency_score, 2),
            'explanation': explanation
        }
    
    def score_tasks(self, tasks: List[Dict]) -> Tuple[List[Dict], Dict]:
        """
        Score and sort all tasks by priority.
        
        Args:
            tasks: List of task dictionaries
        
        Returns:
            Tuple of (sorted scored tasks, metadata with warnings/errors)
        """
        metadata = {
            'warnings': [],
            'errors': [],
            'circular_dependencies': []
        }
        
        if not tasks:
            metadata['warnings'].append("No tasks provided")
            return [], metadata
        
        # Validate and clean task data
        validated_tasks = []
        for i, task in enumerate(tasks):
            try:
                # Ensure required fields exist
                required_fields = ['title', 'due_date', 'estimated_hours', 'importance']
                missing_fields = [f for f in required_fields if f not in task]
                
                if missing_fields:
                    metadata['errors'].append(
                        f"Task {i+1} '{task.get('title', 'Unknown')}' missing fields: {missing_fields}"
                    )
                    continue
                
                # Convert due_date to date object if string
                if isinstance(task['due_date'], str):
                    from datetime import datetime
                    task['due_date'] = datetime.strptime(task['due_date'], '%Y-%m-%d').date()
                
                # Assign ID if not present
                if 'id' not in task or task['id'] is None:
                    task['id'] = i + 1
                
                # Ensure dependencies is a list
                if 'dependencies' not in task:
                    task['dependencies'] = []
                
                validated_tasks.append(task)
            except Exception as e:
                metadata['errors'].append(f"Task {i+1} validation error: {str(e)}")
        
        if not validated_tasks:
            return [], metadata
        
        # Build dependency map
        dependency_map = {
            task['id']: task.get('dependencies', []) 
            for task in validated_tasks
        }
        
        # Check for circular dependencies
        cycles = self.detect_circular_dependencies(dependency_map)
        if cycles:
            metadata['circular_dependencies'] = cycles
            metadata['warnings'].append(
                f"Circular dependencies detected: {cycles}. "
                "These tasks form dependency loops and should be reviewed."
            )
        
        # Score all tasks
        scored_tasks = []
        for task in validated_tasks:
            try:
                score_result = self.calculate_priority_score(
                    task, validated_tasks, dependency_map
                )
                scored_task = {**task, **score_result}
                scored_tasks.append(scored_task)
            except Exception as e:
                metadata['errors'].append(
                    f"Error scoring task '{task['title']}': {str(e)}"
                )
        
        # Sort by priority score (descending)
        scored_tasks.sort(key=lambda x: x['priority_score'], reverse=True)
        
        return scored_tasks, metadata
    
    def get_top_suggestions(
        self, 
        scored_tasks: List[Dict], 
        count: int = 3
    ) -> List[Dict]:
        """
        Get top task suggestions with detailed reasoning.
        
        Args:
            scored_tasks: List of tasks with priority scores
            count: Number of suggestions to return
        
        Returns:
            List of suggestion dictionaries with task and reasoning
        """
        if not scored_tasks:
            return []
        
        suggestions = []
        for i, task in enumerate(scored_tasks[:count], 1):
            # Build detailed reasoning
            reasons = []
            
            if task['urgency_score'] >= 90:
                reasons.append("⚠️ Extremely urgent or overdue")
            elif task['urgency_score'] >= 75:
                reasons.append("📅 Coming up soon")
            
            if task['importance_score'] >= 80:
                reasons.append("⭐ High importance")
            
            if task['effort_score'] >= 80:
                reasons.append("⚡ Quick win - low effort")
            
            if task['dependency_score'] >= 70:
                reasons.append("🔗 Blocks other tasks")
            
            if not reasons:
                reasons.append("Good balance of all factors")
            
            reason_text = ", ".join(reasons)
            
            suggestions.append({
                'task': task,
                'reason': reason_text,
                'recommendation_rank': i
            })
        
        return suggestions

