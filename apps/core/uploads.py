import hashlib
import hmac
import time
import uuid

from django.conf import settings
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView


@method_decorator(ratelimit(key="ip", rate="30/m", method="GET", block=True), name="dispatch")
class ImageKitAuthView(APIView):
    """
    Returns short-lived signature metadata for client-direct ImageKit uploads.
    """

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, *args, **kwargs):
        if not settings.IMAGEKIT_PUBLIC_KEY or not settings.IMAGEKIT_PRIVATE_KEY or not settings.IMAGEKIT_URL_ENDPOINT:
            return JsonResponse(
                {"detail": "Image upload service is not configured."},
                status=503,
            )

        token = uuid.uuid4().hex
        expire = int(time.time()) + 1800
        signed_payload = f"{token}{expire}".encode("utf-8")
        signature = hmac.new(
            settings.IMAGEKIT_PRIVATE_KEY.encode("utf-8"),
            signed_payload,
            hashlib.sha1,
        ).hexdigest()

        return JsonResponse(
            {
                "token": token,
                "expire": expire,
                "signature": signature,
                "publicKey": settings.IMAGEKIT_PUBLIC_KEY,
                "urlEndpoint": settings.IMAGEKIT_URL_ENDPOINT,
            }
        )
