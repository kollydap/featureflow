from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()

ENVIRONMENT_CHOICES = [
    ("development", "Development"),
    ("staging", "Staging"),
    ("production", "Production"),
]


class FeatureFlag(models.Model):
    key = models.SlugField(unique=True, max_length=255)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    enabled = models.BooleanField(default=False)
    rollout_percentage = models.PositiveSmallIntegerField(default=0)
    conditions = models.JSONField(default=dict, blank=True)
    # JSONField instead of ArrayField — works on PostgreSQL and SQLite equally.
    targeted_user_ids = models.JSONField(default=list, blank=True)
    environment = models.CharField(
        max_length=20, choices=ENVIRONMENT_CHOICES, default="production"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_flags",
    )

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return f"{self.key} ({self.environment})"

    def to_dict(self):
        return {
            "id": self.pk,
            "key": self.key,
            "name": self.name,
            "description": self.description,
            "enabled": self.enabled,
            "rollout_percentage": self.rollout_percentage,
            "conditions": self.conditions,
            "targeted_user_ids": self.targeted_user_ids,
            "environment": self.environment,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by_id": self.created_by_id,
        }


class FlagAuditLog(models.Model):
    flag = models.ForeignKey(
        FeatureFlag,
        on_delete=models.CASCADE,
        related_name="audit_logs",
    )
    changed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name="flag_changes",
    )
    previous_state = models.JSONField()
    new_state = models.JSONField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"AuditLog({self.flag.key}, {self.timestamp})"
