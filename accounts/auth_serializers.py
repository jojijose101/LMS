from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed


class LMSLoginSerializer(TokenObtainPairSerializer):
    username_field = 'email'

    def validate(self, attrs):
        data = super().validate(attrs)

        user = self.user

        if not user.is_active:
            raise AuthenticationFailed("This account is inactive.")

        if user.is_blocked:
            raise AuthenticationFailed("Your account has been blocked. Contact admin.")

        data["user"] = {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "is_blocked": user.is_blocked,
            "is_active": user.is_active,
        }
        return data