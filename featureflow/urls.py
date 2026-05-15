from django.urls import include, path
from rest_framework.routers import DefaultRouter

from featureflow.views import FeatureFlagViewSet

router = DefaultRouter()
router.register(r"flags", FeatureFlagViewSet, basename="featureflag")

urlpatterns = [
    path("", include(router.urls)),
]
