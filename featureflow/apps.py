import logging

from django.apps import AppConfig

logger = logging.getLogger(__name__)


class FeatureFlowConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "featureflow"
    verbose_name = "FeatureFlow"

    def ready(self):
        from django.conf import settings as django_settings
        from featureflow import signals  # noqa: F401 — register signal handlers

        if getattr(django_settings, "FEATUREFLOW_SKIP_STARTUP", False):
            return

        from featureflow import cache as flag_cache
        from featureflow.sync import start_subscriber

        try:
            flag_cache.load_all_flags()
        except Exception:
            logger.exception("FeatureFlow: cache warm-up failed.")

        try:
            start_subscriber()
        except Exception:
            logger.exception("FeatureFlow: could not start Redis subscriber thread.")
