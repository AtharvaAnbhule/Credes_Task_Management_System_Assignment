

from django.db import models
from django.core.exceptions import ValidationError
from .user import User


class Task(models.Model):
    

    class StatusChoices(models.TextChoices):
       
        TODO = 'To-Do', 'To Do'
        IN_PROGRESS = 'In-Progress', 'In Progress'
        DONE = 'Done', 'Done'

    title = models.CharField(max_length=255)
    description = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=StatusChoices.choices,
        default=StatusChoices.TODO
    )
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='assigned_tasks'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'task'
        ordering = ['-created_at']
        verbose_name = 'Task'
        verbose_name_plural = 'Tasks'
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['assigned_to']),
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
      
        return self.title

    def clean(self):
     
        if self.assigned_to and not self.assigned_to.is_active:
            raise ValidationError(
                'Cannot assign tasks to inactive users.'
            )

    @staticmethod
    def get_valid_transitions(current_status):
      
        transitions = {
            Task.StatusChoices.TODO: [Task.StatusChoices.IN_PROGRESS],
            Task.StatusChoices.IN_PROGRESS: [Task.StatusChoices.DONE],
            Task.StatusChoices.DONE: [],
        }
        return transitions.get(current_status, [])

    def can_transition_to(self, new_status):
       
        return new_status in self.get_valid_transitions(self.status)
