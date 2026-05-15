from django.contrib import admin

from featureflow.models import FeatureFlag, FlagAuditLog


@admin.register(FeatureFlag)
class FeatureFlagAdmin(admin.ModelAdmin):
    list_display = ["key", "name", "enabled", "rollout_percentage", "environment", "updated_at"]
    search_fields = ["key", "name"]
    list_filter = ["enabled", "environment"]
    readonly_fields = ["created_at", "updated_at", "created_by"]

    def save_model(self, request, obj, form, change):
        from featureflow.signals import set_audit_context

        if change:
            try:
                previous = FeatureFlag.objects.get(pk=obj.pk).to_dict()
                set_audit_context(previous, request.user)
            except FeatureFlag.DoesNotExist:
                pass
        else:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(FlagAuditLog)
class FlagAuditLogAdmin(admin.ModelAdmin):
    list_display = ["flag", "changed_by", "timestamp"]
    list_filter = ["flag"]
    readonly_fields = ["flag", "changed_by", "previous_state", "new_state", "timestamp"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
