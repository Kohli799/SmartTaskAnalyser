"""
API views for Smart Task Analyzer.
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime

from .serializers import (
    TaskInputSerializer, 
    TaskOutputSerializer, 
    SuggestedTaskSerializer
)
from .scoring import TaskPriorityScorer


@api_view(['POST'])
def analyze_tasks(request):
    """
    POST /api/tasks/analyze/
    
    Accepts a list of tasks and returns them sorted by priority score.
    Supports different scoring strategies via query parameter.
    
    Request Body:
    {
        "tasks": [
            {
                "id": 1,
                "title": "Fix login bug",
                "due_date": "2025-11-30",
                "estimated_hours": 3,
                "importance": 8,
                "dependencies": []
            },
            ...
        ],
        "strategy": "smart_balance"  // optional
    }
    
    Query Parameters:
    - strategy: One of 'smart_balance', 'fastest_wins', 'high_impact', 'deadline_driven'
    
    Response:
    {
        "tasks": [ ... sorted tasks with scores ... ],
        "metadata": {
            "total_tasks": 10,
            "strategy_used": "smart_balance",
            "warnings": [],
            "errors": []
        }
    }
    """
    # Get strategy from request body or query params
    strategy = request.data.get('strategy', request.query_params.get('strategy', 'smart_balance'))
    
    # Validate input
    tasks_data = request.data.get('tasks', [])
    
    if not tasks_data:
        return Response(
            {
                'error': 'No tasks provided',
                'message': 'Please provide a "tasks" array in the request body'
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if not isinstance(tasks_data, list):
        return Response(
            {
                'error': 'Invalid format',
                'message': '"tasks" must be an array'
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate each task
    errors = []
    validated_tasks = []
    
    for i, task_data in enumerate(tasks_data):
        serializer = TaskInputSerializer(data=task_data)
        if serializer.is_valid():
            validated_tasks.append(serializer.validated_data)
        else:
            errors.append({
                'task_index': i,
                'task_title': task_data.get('title', 'Unknown'),
                'errors': serializer.errors
            })
    
    # If all tasks failed validation, return error
    if not validated_tasks:
        return Response(
            {
                'error': 'All tasks failed validation',
                'validation_errors': errors
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Initialize scorer with strategy
    scorer = TaskPriorityScorer(strategy=strategy)
    
    try:
        # Score and sort tasks
        scored_tasks, scoring_metadata = scorer.score_tasks(validated_tasks)
        
        # Serialize output
        output_serializer = TaskOutputSerializer(scored_tasks, many=True)
        
        # Combine validation errors with scoring metadata
        all_warnings = scoring_metadata.get('warnings', [])
        if errors:
            all_warnings.append(f"{len(errors)} task(s) had validation errors and were skipped")
        
        response_data = {
            'tasks': output_serializer.data,
            'metadata': {
                'total_tasks': len(scored_tasks),
                'strategy_used': strategy,
                'warnings': all_warnings,
                'errors': scoring_metadata.get('errors', []),
                'circular_dependencies': scoring_metadata.get('circular_dependencies', []),
                'validation_errors': errors if errors else None
            }
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {
                'error': 'Internal scoring error',
                'message': str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def suggest_tasks(request):
    """
    POST /api/tasks/suggest/
    
    Returns the top 3 tasks the user should work on today with explanations.
    
    Request Body:
    {
        "tasks": [ ... array of tasks ... ],
        "strategy": "smart_balance",  // optional
        "count": 3  // optional, defaults to 3
    }
    
    Response:
    {
        "suggestions": [
            {
                "task": { ... task with scores ... },
                "reason": "Extremely urgent or overdue, High importance",
                "recommendation_rank": 1
            },
            ...
        ],
        "metadata": { ... }
    }
    """
    # Get parameters
    strategy = request.data.get('strategy', request.query_params.get('strategy', 'smart_balance'))
    count = request.data.get('count', 3)
    
    # Validate count
    try:
        count = int(count)
        if count < 1 or count > 10:
            count = 3
    except (ValueError, TypeError):
        count = 3
    
    # Get and validate tasks
    tasks_data = request.data.get('tasks', [])
    
    if not tasks_data:
        return Response(
            {
                'error': 'No tasks provided',
                'message': 'Please provide a "tasks" array in the request body'
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate tasks
    validated_tasks = []
    for task_data in tasks_data:
        serializer = TaskInputSerializer(data=task_data)
        if serializer.is_valid():
            validated_tasks.append(serializer.validated_data)
    
    if not validated_tasks:
        return Response(
            {
                'error': 'No valid tasks found',
                'message': 'All tasks failed validation'
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Score tasks
    scorer = TaskPriorityScorer(strategy=strategy)
    
    try:
        scored_tasks, scoring_metadata = scorer.score_tasks(validated_tasks)
        
        # Get top suggestions
        suggestions = scorer.get_top_suggestions(scored_tasks, count=count)
        
        # Serialize output
        output_serializer = SuggestedTaskSerializer(suggestions, many=True)
        
        response_data = {
            'suggestions': output_serializer.data,
            'metadata': {
                'total_tasks_analyzed': len(scored_tasks),
                'suggestions_count': len(suggestions),
                'strategy_used': strategy,
                'warnings': scoring_metadata.get('warnings', []),
                'errors': scoring_metadata.get('errors', []),
                'circular_dependencies': scoring_metadata.get('circular_dependencies', [])
            },
            'message': f"Based on {strategy} strategy, here are your top {len(suggestions)} recommended tasks"
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response(
            {
                'error': 'Internal scoring error',
                'message': str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def health_check(request):
    """
    GET /api/health/
    
    Simple health check endpoint to verify the API is running.
    """
    return Response(
        {
            'status': 'healthy',
            'service': 'Smart Task Analyzer API',
            'version': '1.0.0',
            'available_strategies': [
                'smart_balance',
                'fastest_wins',
                'high_impact',
                'deadline_driven'
            ]
        },
        status=status.HTTP_200_OK
    )

