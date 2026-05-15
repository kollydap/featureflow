from django.contrib.auth import get_user_model
from rest_framework import serializers

from featureflow.models import FeatureFlag, FlagAuditLog
from featureflow.signals import set_audit_context

User = get_user_model()


class FeatureFlagSerializer(serializers.ModelSerializer):
    created_by = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = FeatureFlag
        fields = [
            "id",
            "key",
            "name",
            "description",
            "enabled",
            "rollout_percentage",
            "conditions",
            "targeted_user_ids",
            "environment",
            "created_at",
            "updated_at",
            "created_by",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]

    def validate_rollout_percentage(self, value):
        if not (0 <= value <= 100):
            raise serializers.ValidationError("Must be between 0 and 100.")
        return value

    def update(self, instance, validated_data):
        previous_state = instance.to_dict()
        changed_by = self.context["request"].user
        set_audit_context(previous_state, changed_by)
        return super().update(instance, validated_data)


class FlagAuditLogSerializer(serializers.ModelSerializer):
    changed_by = serializers.StringRelatedField()

    class Meta:
        model = FlagAuditLog
        fields = ["id", "changed_by", "previous_state", "new_state", "timestamp"]
        read_only_fields = fields
