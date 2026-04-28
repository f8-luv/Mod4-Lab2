from django.shortcuts import render

import json
import logging

from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated

from django_ratelimit.decorators import ratelimit

from .encryption import encrypt
from .models import PaymentRecord
from .serializers import PaymentRecordSerializer
from .permissions import IsOwner

logger = logging.getLogger('payments')


@csrf_exempt
@require_POST
@ratelimit(key='ip', rate='5/m', block=False)
def login_view(request):

    # Rate limit check (returns JSON instead of HTML 403)
    if getattr(request, 'limited', False):
        return JsonResponse({
            "status": "error",
            "message": "Too many requests. Try again later."
        }, status=429)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    username = data.get('username', '')
    password = data.get('password', '')

    user = authenticate(request, username=username, password=password)

    if user is not None:
        logger.info(f"Successful login: {username}")
        return JsonResponse({
            'status': 'ok',
            'message': 'Login successful'
        })

    else:
        logger.warning(
            f"Failed login attempt for user: {username} "
            f"from IP: {request.META.get('REMOTE_ADDR')}"
        )
        return JsonResponse({
            'status': 'error',
            'message': 'Invalid credentials'
        }, status=401)


class PaymentRecordViewSet(ModelViewSet):
    serializer_class = PaymentRecordSerializer

    def get_queryset(self):
        return PaymentRecord.objects.filter(
            owner=self.request.user
        ).order_by('-created_at')

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy', 'retrieve']:
            return [IsAuthenticated(), IsOwner()]
        return [IsAuthenticated()]