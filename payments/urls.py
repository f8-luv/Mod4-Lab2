from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PaymentRecordViewSet, login_view

router = DefaultRouter()
router.register(r'payments', PaymentRecordViewSet, basename='payment')

urlpatterns = [
    path('', include(router.urls)),
    path('login/', login_view, name='login'),
]