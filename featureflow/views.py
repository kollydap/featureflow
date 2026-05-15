from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from featureflow.models import FeatureFlag, FlagAuditLog
from featureflow.serializers import FeatureFlagSerializer, FlagAuditLogSerializer
from featureflow.signals import set_audit_context


class FeatureFlagViewSet(ModelViewSet):
    queryset = FeatureFlag.objects.all()
    serializer_class = FeatureFlagSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = "key"

    def get_queryset(self):
        qs = super().get_queryset()
        env = self.request.query_params.get("environment")
        if env:
            qs = qs.filter(environment=env)
        return qs

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def enable(self, request, key=None):
        flag = self.get_object()
        previous = flag.to_dict()
        set_audit_context(previous, request.user)
        flag.enabled = True
        flag.rollout_percentage = 100
        flag.save()
        return Response(FeatureFlagSerializer(flag, context={"request": request}).data)

    @action(detail=True, methods=["post"])
    def disable(self, request, key=None):
        flag = self.get_object()
        previous = flag.to_dict()
        set_audit_context(previous, request.user)
        flag.enabled = False
        flag.save()
        return Response(FeatureFlagSerializer(flag, context={"request": request}).data)

    @action(detail=True, methods=["get"])
    def audit(self, request, key=None):
        flag = self.get_object()
        logs = FlagAuditLog.objects.filter(flag=flag)
        serializer = FlagAuditLogSerializer(logs, many=True)
        return Response(serializer.data)
