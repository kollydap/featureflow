default_app_config = "featureflow.apps.FeatureFlowConfig"


def feature_enabled(key: str, user=None, tenant=None, context: dict = None) -> bool:
    from featureflow.engine import feature_enabled as _fe

    return _fe(key, user=user, tenant=tenant, context=context)


def enable(key: str):
    from featureflow.models import FeatureFlag
    from featureflow.signals import set_audit_context

    flag = FeatureFlag.objects.get(key=key)
    previous = flag.to_dict()
    set_audit_context(previous, None)
    flag.enabled = True
    flag.rollout_percentage = 100
    flag.save()


def disable(key: str):
    from featureflow.models import FeatureFlag
    from featureflow.signals import set_audit_context

    flag = FeatureFlag.objects.get(key=key)
    previous = flag.to_dict()
    set_audit_context(previous, None)
    flag.enabled = False
    flag.save()
