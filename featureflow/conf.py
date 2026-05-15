from django.conf import settings


class FeatureFlowSettings:
    _defaults = {
        "REDIS_URL": "redis://localhost:6379",
        "ENV": "production",
        "CACHE_TTL": 300,
        "DEFAULT_VALUE": False,
    }

    def __getattr__(self, name):
        user_settings = getattr(settings, "FEATUREFLOW", {})
        if name in user_settings:
            return user_settings[name]
        if name in self._defaults:
            return self._defaults[name]
        raise AttributeError(f"FeatureFlow has no setting '{name}'")


featureflow_settings = FeatureFlowSettings()
