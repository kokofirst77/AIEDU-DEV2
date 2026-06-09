from django.db import models
import uuid


class InviteCode(models.Model):
    code       = models.CharField(max_length=20, unique=True)
    is_used    = models.BooleanField(default=False)
    used_by    = models.CharField(max_length=150, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.code} ({"사용됨" if self.is_used else "미사용"})'

    @staticmethod
    def generate_code():
        return str(uuid.uuid4())[:8].upper()
