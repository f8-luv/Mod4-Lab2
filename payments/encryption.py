from cryptography.fernet import Fernet
from django.conf import settings

cipher = Fernet(settings.ENCRYPTION_KEY)

def encrypt(data):
    return cipher.encrypt(data.encode())

def decrypt(token):
    return cipher.decrypt(token).decode()