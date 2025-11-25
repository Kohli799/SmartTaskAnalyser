"""
Task models for the Smart Task Analyzer.
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Task(models.Model):
    """
    Task model representing a task with all necessary attributes for priority scoring.
    """
    title = models.CharField(max_length=255)
    due_date = models.DateField()
    estimated_hours = models.FloatField(validators=[MinValueValidator(0.1)])
    importance = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text="Importance rating from 1-10"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} (Due: {self.due_date})"


class TaskDependency(models.Model):
    """
    Model to represent task dependencies.
    A task can depend on other tasks (blocking tasks).
    """
    task = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='blocked_by'
    )
    depends_on = models.ForeignKey(
        Task,
        on_delete=models.CASCADE,
        related_name='blocking'
    )

    class Meta:
        unique_together = ('task', 'depends_on')
        verbose_name_plural = 'Task dependencies'

    def __str__(self):
        return f"{self.task.title} depends on {self.depends_on.title}"

