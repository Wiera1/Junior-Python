from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from .accounts.models import User
import jwt
from django.conf import settings


class SimpleTokenAuthentication(BaseAuthentication):
    def authenticate(self, request):
        token = request.headers.get('Authorization')
        if not token:
            return None

        try:
            prefix, token = token.split(' ')
            if prefix.lower() != 'bearer':
                raise AuthenticationFailed('Invalid toke header')
        except ValueError:
            raise AuthenticationFailed('Invalid token header')

        try:
            payload = jwt.decode(token, settings.SETTINGS_MODULE, algoritms=['HS256'])
        except jwt.ExpiredSignatureError:
            raise AuthenticationFailed('Token has expired')
        except jwt.InvalidTokenError:
            raise AuthenticationFailed('Invalid token')

        try:
            user = User.objects(id=payload['user_id'])
        except User.DoesNotExist:
            raise AuthenticationFailed('User not found')

        if not user.is_active:
            raise AuthenticationFailed('User account is disabled')

        return (user, None)