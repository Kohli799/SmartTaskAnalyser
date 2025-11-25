"""
Serializers for Task API endpoints.
"""
from rest_framework import serializers
from datetime import date


class TaskInputSerializer(serializers.Serializer):
    """
    Serializer for task input data (without database persistence).
    Used for analyzing tasks sent via API.
    """
    id = serializers.IntegerField(required=False, allow_null=True)
    title = serializers.CharField(max_length=255)
    due_date = serializers.DateField()
    estimated_hours = serializers.FloatField(min_value=0.1)
    importance = serializers.IntegerField(min_value=1, max_value=10)
    dependencies = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        default=list
    )

    def validate_due_date(self, value):
        """Validate due_date - allow past dates but flag them."""
        # We don't reject past dates, but the algorithm will handle them
        return value

    def validate_dependencies(self, value):
        """Validate dependencies list."""
        if value is None:
            return []
        # Check for self-referencing
        task_id = self.initial_data.get('id')
        if task_id and task_id in value:
            raise serializers.ValidationError("Task cannot depend on itself")
        return value


class TaskOutputSerializer(serializers.Serializer):
    """
    Serializer for task output with priority score and explanation.
    """
    id = serializers.IntegerField(required=False, allow_null=True)
    title = serializers.CharField()
    due_date = serializers.DateField()
    estimated_hours = serializers.FloatField()
    importance = serializers.IntegerField()
    dependencies = serializers.ListField(child=serializers.IntegerField())
    priority_score = serializers.FloatField()
    priority_level = serializers.CharField()  # HIGH, MEDIUM, LOW
    explanation = serializers.CharField()
    urgency_score = serializers.FloatField()
    importance_score = serializers.FloatField()
    effort_score = serializers.FloatField()
    dependency_score = serializers.FloatField()


class SuggestedTaskSerializer(serializers.Serializer):
    """
    Serializer for suggested tasks with detailed reasoning.
    """
    task = TaskOutputSerializer()
    reason = serializers.CharField()
    recommendation_rank = serializers.IntegerField()

