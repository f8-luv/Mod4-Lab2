from django.db import models
from django.contrib.auth.models import User
from .encryption import encrypt, decrypt


# Create your models here.
class PaymentRecord(models.Model):
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='payments'
    )
    card_number_encrypted = models.TextField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def set_card_number(self, raw_number: str):
        self.card_number_encrypted = encrypt(raw_number)

    def get_card_number(self) -> str:
        try:
            return decrypt(self.card_number_encrypted)
        except Exception:
            return "Invalid encrypted data"

    def __str__(self):
        return f"Payment #{self.id} — {self.owner.username}"