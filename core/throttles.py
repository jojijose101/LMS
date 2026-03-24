from rest_framework.throttling import UserRateThrottle


class LoginRateThrottle(UserRateThrottle):
    scope = 'login'


class AIRateThrottle(UserRateThrottle):
    scope = 'ai'


class ChatRateThrottle(UserRateThrottle):
    scope = 'chat'