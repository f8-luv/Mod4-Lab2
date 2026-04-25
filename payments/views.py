from django.shortcuts import render

# Create your views here.
import json
import logging

from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated

from ratelimit.decorators import ratelimit

from .models import PaymentRecord
from .serializers import PaymentRecordSerializer
from .permissions import IsOwner

logger = logging.getLogger(__name__)

@csrf_exempt
@require_POST
@ratelimit(key='ip', rate='5/m', block=True)
def login_view(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    username = data.get('username', '')
    password = data.get('password', '')
    user = authenticate(request, username=username, password=password)

    if user is not None:
        logger.info(f"Successful login: {username}")
        return JsonResponse({'status': 'ok', 'message': 'Login successful'})
    else:
        logger.warning(
            f"Failed login attempt for user: {username} "
            f"from IP: {request.META.get('REMOTE_ADDR')}"
        )
        return JsonResponse(
            {'status': 'error', 'message': 'Invalid credentials'},
            status=401
        )



class PaymentRecordViewSet(ModelViewSet):
    serializer_class = PaymentRecordSerializer

    def get_queryset(self):
        # Users only see their own payment records
        return PaymentRecord.objects.filter(
            owner=self.request.user
        ).order_by('-created_at')

    def get_permissions(self):
        if self.action in ['update', 'partial_update', 'destroy', 'retrieve']:
            return [IsAuthenticated(), IsOwner()]
        return [IsAuthenticated()]