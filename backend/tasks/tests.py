"""
Comprehensive unit tests for Smart Task Analyzer.

Tests cover:
- Priority scoring algorithm
- Edge cases (overdue tasks, missing data, circular dependencies)
- API endpoints
- Different sorting strategies
"""

from django.test import TestCase, Client
from datetime import date, timedelta
import json

from .scoring import TaskPriorityScorer, CircularDependencyError


class TaskPriorityScorerTests(TestCase):
    """Test the priority scoring algorithm."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.scorer = TaskPriorityScorer(strategy='smart_balance')
        self.today = date.today()
    
    def test_urgency_score_overdue_task(self):
        """Test that overdue tasks get maximum urgency score."""
        overdue_date = self.today - timedelta(days=5)
        score, explanation = self.scorer.calculate_urgency_score(overdue_date)
        
        self.assertGreaterEqual(score, 100)
        self.assertIn('OVERDUE', explanation)
    
    def test_urgency_score_due_today(self):
        """Test that tasks due today get very high urgency score."""
        score, explanation = self.scorer.calculate_urgency_score(self.today)
        
        self.assertEqual(score, 95)
        self.assertIn('TODAY', explanation)
    
    def test_urgency_score_future_task(self):
        """Test that future tasks get lower urgency scores."""
        future_date = self.today + timedelta(days=30)
        score, explanation = self.scorer.calculate_urgency_score(future_date)
        
        self.assertLess(score, 60)
        self.assertIn('30', explanation)
    
    def test_importance_score_calculation(self):
        """Test importance score normalization."""
        # Test minimum importance
        score_min, _ = self.scorer.calculate_importance_score(1)
        self.assertEqual(score_min, 10.0)
        
        # Test maximum importance
        score_max, _ = self.scorer.calculate_importance_score(10)
        self.assertEqual(score_max, 100.0)
        
        # Test middle importance
        score_mid, explanation = self.scorer.calculate_importance_score(5)
        self.assertEqual(score_mid, 50.0)
        self.assertIn('5/10', explanation)
    
    def test_effort_score_quick_wins(self):
        """Test that low-effort tasks get higher effort scores."""
        score_quick, explanation = self.scorer.calculate_effort_score(1.0)
        score_long, _ = self.scorer.calculate_effort_score(20.0)
        
        self.assertGreater(score_quick, score_long)
        self.assertIn('Quick Win', explanation)
    
    def test_effort_score_large_tasks(self):
        """Test that large tasks get lower effort scores."""
        score, explanation = self.scorer.calculate_effort_score(16.0)
        
        self.assertLess(score, 40)
        self.assertIn('Large', explanation)
    
    def test_dependency_score_blocking_tasks(self):
        """Test that tasks blocking others get higher dependency scores."""
        tasks = [
            {'id': 1, 'title': 'Task 1', 'dependencies': []},
            {'id': 2, 'title': 'Task 2', 'dependencies': [1]},
            {'id': 3, 'title': 'Task 3', 'dependencies': [1]},
        ]
        dependency_map = {task['id']: task['dependencies'] for task in tasks}
        
        # Task 1 blocks 2 tasks
        score_blocking, explanation = self.scorer.calculate_dependency_score(1, tasks, dependency_map)
        # Task 2 blocks nothing
        score_normal, _ = self.scorer.calculate_dependency_score(2, tasks, dependency_map)
        
        self.assertGreater(score_blocking, score_normal)
        self.assertIn('Blocks', explanation)
    
    def test_circular_dependency_detection(self):
        """Test detection of circular dependencies."""
        # Create circular dependency: 1 -> 2 -> 3 -> 1
        dependency_map = {
            1: [3],
            2: [1],
            3: [2]
        }
        
        cycles = self.scorer.detect_circular_dependencies(dependency_map)
        
        self.assertGreater(len(cycles), 0)
    
    def test_no_circular_dependency(self):
        """Test that valid dependency chains are not flagged as circular."""
        # Valid chain: 1 -> 2 -> 3
        dependency_map = {
            1: [],
            2: [1],
            3: [2]
        }
        
        cycles = self.scorer.detect_circular_dependencies(dependency_map)
        
        self.assertEqual(len(cycles), 0)
    
    def test_score_tasks_basic(self):
        """Test basic task scoring functionality."""
        tasks = [
            {
                'id': 1,
                'title': 'Urgent task',
                'due_date': self.today + timedelta(days=1),
                'estimated_hours': 2.0,
                'importance': 9,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'Low priority task',
                'due_date': self.today + timedelta(days=30),
                'estimated_hours': 10.0,
                'importance': 3,
                'dependencies': []
            }
        ]
        
        scored_tasks, metadata = self.scorer.score_tasks(tasks)
        
        self.assertEqual(len(scored_tasks), 2)
        # Urgent task should be first
        self.assertEqual(scored_tasks[0]['title'], 'Urgent task')
        self.assertGreater(scored_tasks[0]['priority_score'], scored_tasks[1]['priority_score'])
    
    def test_score_tasks_empty_list(self):
        """Test scoring with empty task list."""
        scored_tasks, metadata = self.scorer.score_tasks([])
        
        self.assertEqual(len(scored_tasks), 0)
        self.assertGreater(len(metadata['warnings']), 0)
    
    def test_score_tasks_missing_fields(self):
        """Test handling of tasks with missing required fields."""
        tasks = [
            {
                'id': 1,
                'title': 'Incomplete task',
                # Missing due_date, estimated_hours, importance
            },
            {
                'id': 2,
                'title': 'Complete task',
                'due_date': self.today + timedelta(days=5),
                'estimated_hours': 3.0,
                'importance': 7,
                'dependencies': []
            }
        ]
        
        scored_tasks, metadata = self.scorer.score_tasks(tasks)
        
        # Only the complete task should be scored
        self.assertEqual(len(scored_tasks), 1)
        self.assertEqual(scored_tasks[0]['title'], 'Complete task')
        self.assertGreater(len(metadata['errors']), 0)
    
    def test_different_strategies(self):
        """Test that different strategies produce different results."""
        tasks = [
            {
                'id': 1,
                'title': 'Quick important task',
                'due_date': self.today + timedelta(days=10),
                'estimated_hours': 1.0,
                'importance': 10,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'Urgent large task',
                'due_date': self.today + timedelta(days=1),
                'estimated_hours': 20.0,
                'importance': 5,
                'dependencies': []
            }
        ]
        
        # Test with fastest_wins strategy
        scorer_fastest = TaskPriorityScorer(strategy='fastest_wins')
        scored_fastest, _ = scorer_fastest.score_tasks(tasks)
        
        # Test with deadline_driven strategy
        scorer_deadline = TaskPriorityScorer(strategy='deadline_driven')
        scored_deadline, _ = scorer_deadline.score_tasks(tasks)
        
        # Fastest wins should prioritize the quick task
        self.assertEqual(scored_fastest[0]['id'], 1)
        
        # Deadline driven should prioritize the urgent task
        self.assertEqual(scored_deadline[0]['id'], 2)
    
    def test_top_suggestions(self):
        """Test getting top task suggestions."""
        scored_tasks = [
            {
                'id': 1,
                'title': 'Task 1',
                'priority_score': 95.0,
                'urgency_score': 100.0,
                'importance_score': 90.0,
                'effort_score': 95.0,
                'dependency_score': 85.0
            },
            {
                'id': 2,
                'title': 'Task 2',
                'priority_score': 75.0,
                'urgency_score': 70.0,
                'importance_score': 80.0,
                'effort_score': 75.0,
                'dependency_score': 70.0
            },
            {
                'id': 3,
                'title': 'Task 3',
                'priority_score': 55.0,
                'urgency_score': 50.0,
                'importance_score': 60.0,
                'effort_score': 55.0,
                'dependency_score': 50.0
            }
        ]
        
        suggestions = self.scorer.get_top_suggestions(scored_tasks, count=2)
        
        self.assertEqual(len(suggestions), 2)
        self.assertEqual(suggestions[0]['recommendation_rank'], 1)
        self.assertEqual(suggestions[0]['task']['id'], 1)
        self.assertIn('reason', suggestions[0])
    
    def test_priority_level_assignment(self):
        """Test that priority levels are correctly assigned."""
        tasks = [
            {
                'id': 1,
                'title': 'High priority',
                'due_date': self.today,
                'estimated_hours': 1.0,
                'importance': 10,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'Medium priority',
                'due_date': self.today + timedelta(days=10),
                'estimated_hours': 5.0,
                'importance': 5,
                'dependencies': []
            },
            {
                'id': 3,
                'title': 'Low priority',
                'due_date': self.today + timedelta(days=60),
                'estimated_hours': 20.0,
                'importance': 2,
                'dependencies': []
            }
        ]
        
        scored_tasks, _ = self.scorer.score_tasks(tasks)
        
        # Check priority levels
        self.assertEqual(scored_tasks[0]['priority_level'], 'HIGH')
        # Middle task could be HIGH or MEDIUM depending on exact score
        self.assertIn(scored_tasks[2]['priority_level'], ['LOW', 'MEDIUM'])


class APIEndpointTests(TestCase):
    """Test the API endpoints."""
    
    def setUp(self):
        """Set up test client."""
        self.client = Client()
        self.today = date.today()
    
    def test_analyze_tasks_endpoint_success(self):
        """Test successful task analysis via API."""
        tasks = [
            {
                'id': 1,
                'title': 'Test task',
                'due_date': str(self.today + timedelta(days=7)),
                'estimated_hours': 3.0,
                'importance': 8,
                'dependencies': []
            }
        ]
        
        response = self.client.post(
            '/api/tasks/analyze/',
            data=json.dumps({'tasks': tasks}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('tasks', data)
        self.assertIn('metadata', data)
        self.assertEqual(len(data['tasks']), 1)
    
    def test_analyze_tasks_empty_request(self):
        """Test analyze endpoint with empty task list."""
        response = self.client.post(
            '/api/tasks/analyze/',
            data=json.dumps({'tasks': []}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('error', data)
    
    def test_analyze_tasks_invalid_data(self):
        """Test analyze endpoint with invalid task data."""
        tasks = [
            {
                'title': 'Invalid task',
                # Missing required fields
            }
        ]
        
        response = self.client.post(
            '/api/tasks/analyze/',
            data=json.dumps({'tasks': tasks}),
            content_type='application/json'
        )
        
        # Should return 400 or handle gracefully
        self.assertIn(response.status_code, [200, 400])
    
    def test_analyze_tasks_with_strategy(self):
        """Test analyze endpoint with different strategies."""
        tasks = [
            {
                'id': 1,
                'title': 'Test task',
                'due_date': str(self.today + timedelta(days=7)),
                'estimated_hours': 3.0,
                'importance': 8,
                'dependencies': []
            }
        ]
        
        strategies = ['smart_balance', 'fastest_wins', 'high_impact', 'deadline_driven']
        
        for strategy in strategies:
            response = self.client.post(
                '/api/tasks/analyze/',
                data=json.dumps({'tasks': tasks, 'strategy': strategy}),
                content_type='application/json'
            )
            
            self.assertEqual(response.status_code, 200)
            data = response.json()
            self.assertEqual(data['metadata']['strategy_used'], strategy)
    
    def test_suggest_tasks_endpoint_success(self):
        """Test successful task suggestions via API."""
        tasks = [
            {
                'id': 1,
                'title': 'Task 1',
                'due_date': str(self.today + timedelta(days=1)),
                'estimated_hours': 2.0,
                'importance': 9,
                'dependencies': []
            },
            {
                'id': 2,
                'title': 'Task 2',
                'due_date': str(self.today + timedelta(days=10)),
                'estimated_hours': 5.0,
                'importance': 5,
                'dependencies': []
            }
        ]
        
        response = self.client.post(
            '/api/tasks/suggest/',
            data=json.dumps({'tasks': tasks, 'count': 3}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('suggestions', data)
        self.assertIn('metadata', data)
        self.assertLessEqual(len(data['suggestions']), 3)
    
    def test_suggest_tasks_empty_request(self):
        """Test suggest endpoint with empty task list."""
        response = self.client.post(
            '/api/tasks/suggest/',
            data=json.dumps({'tasks': []}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
    
    def test_health_check_endpoint(self):
        """Test the health check endpoint."""
        response = self.client.get('/api/health/')
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['status'], 'healthy')
        self.assertIn('available_strategies', data)


class EdgeCaseTests(TestCase):
    """Test edge cases and error handling."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.scorer = TaskPriorityScorer()
        self.today = date.today()
    
    def test_task_with_self_dependency(self):
        """Test handling of task depending on itself."""
        tasks = [
            {
                'id': 1,
                'title': 'Self-referencing task',
                'due_date': self.today + timedelta(days=5),
                'estimated_hours': 3.0,
                'importance': 5,
                'dependencies': [1]  # Depends on itself
            }
        ]
        
        # Should handle gracefully
        scored_tasks, metadata = self.scorer.score_tasks(tasks)
        
        # Task should still be scored
        self.assertEqual(len(scored_tasks), 1)
    
    def test_task_with_nonexistent_dependency(self):
        """Test handling of dependency on non-existent task."""
        tasks = [
            {
                'id': 1,
                'title': 'Task with invalid dependency',
                'due_date': self.today + timedelta(days=5),
                'estimated_hours': 3.0,
                'importance': 5,
                'dependencies': [999]  # Non-existent task
            }
        ]
        
        # Should handle gracefully
        scored_tasks, metadata = self.scorer.score_tasks(tasks)
        
        self.assertEqual(len(scored_tasks), 1)
    
    def test_task_with_extreme_overdue_date(self):
        """Test handling of extremely overdue task."""
        extreme_overdue = self.today - timedelta(days=365)
        score, explanation = self.scorer.calculate_urgency_score(extreme_overdue)
        
        # Should handle extreme dates
        self.assertIsInstance(score, float)
        self.assertGreater(score, 0)
        self.assertIn('OVERDUE', explanation)
    
    def test_task_with_zero_estimated_hours(self):
        """Test handling of invalid estimated hours."""
        # Note: The serializer should catch this, but test the scorer
        # The scorer expects valid data, but let's test boundary
        score, explanation = self.scorer.calculate_effort_score(0.1)
        
        self.assertIsInstance(score, float)
        self.assertGreater(score, 0)
    
    def test_task_with_extreme_estimated_hours(self):
        """Test handling of extremely large estimated hours."""
        score, explanation = self.scorer.calculate_effort_score(1000.0)
        
        self.assertIsInstance(score, float)
        self.assertGreater(score, 0)
        self.assertIn('Very Large', explanation)
    
    def test_multiple_circular_dependencies(self):
        """Test detection of multiple separate circular dependency chains."""
        dependency_map = {
            1: [2],
            2: [1],
            3: [4],
            4: [3]
        }
        
        cycles = self.scorer.detect_circular_dependencies(dependency_map)
        
        # Should detect at least one cycle
        self.assertGreater(len(cycles), 0)
    
    def test_complex_dependency_chain(self):
        """Test complex but valid dependency chain."""
        tasks = [
            {'id': 1, 'title': 'Task 1', 'dependencies': []},
            {'id': 2, 'title': 'Task 2', 'dependencies': [1]},
            {'id': 3, 'title': 'Task 3', 'dependencies': [1]},
            {'id': 4, 'title': 'Task 4', 'dependencies': [2, 3]},
        ]
        
        for task in tasks:
            task.update({
                'due_date': self.today + timedelta(days=7),
                'estimated_hours': 3.0,
                'importance': 5
            })
        
        scored_tasks, metadata = self.scorer.score_tasks(tasks)
        
        # All tasks should be scored
        self.assertEqual(len(scored_tasks), 4)
        # No circular dependencies
        self.assertEqual(len(metadata.get('circular_dependencies', [])), 0)

