from django.db import models


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    contact = models.CharField(max_length=160, help_text="Email or phone number")
    subject = models.CharField(max_length=160)
    message = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} — {self.subject}"
