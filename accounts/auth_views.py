from rest_framework_simplejwt.views import TokenObtainPairView
from .auth_serializers import LMSLoginSerializer


class LMSLoginView(TokenObtainPairView):
    serializer_class = LMSLoginSerializer