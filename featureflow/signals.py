import threading

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from featureflow import cache as flag_cache
from featureflow.models import FeatureFlag
from featureflow.sync import publish_flag

# Thread-local storage for audit state set by serializers/views before saving.
_audit_state = threading.local()


def set_audit_context(previous_state: dict, changed_by=None):
    _audit_state.previous_state = previous_state
    _audit_state.changed_by = changed_by


def clear_audit_context():
    _audit_state.previous_state = None
    _audit_state.changed_by = None


@receiver(post_save, sender=FeatureFlag)
def on_flag_saved(sender, instance, created, **kwargs):
    data = instance.to_dict()

    # Update local cache immediately.
    flag_cache.set_flag(data)

    # Broadcast to other workers.
    publish_flag(data)

    # Write audit log if context was set.
    previous = getattr(_audit_state, "previous_state", None)
    changed_by = getattr(_audit_state, "changed_by", None)

    if not created and previous is not None:
        from featureflow.models import FlagAuditLog

        FlagAuditLog.objects.create(
            flag=instance,
            changed_by=changed_by,
            previous_state=previous,
            new_state=data,
        )
        clear_audit_context()


@receiver(post_delete, sender=FeatureFlag)
def on_flag_deleted(sender, instance, **kwargs):
    flag_cache.delete_flag(instance.key)
    publish_flag({"key": instance.key, "_action": "delete"})
