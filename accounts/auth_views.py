from rest_framework_simplejwt.views import TokenObtainPairView
from .auth_serializers import LMSLoginSerializer
from core.throttles import LoginRateThrottle


class LMSLoginView(TokenObtainPairView):
    serializer_class = LMSLoginSerializer
    throttle_classes = [LoginRateThrottle]