from django.db import models


class SMSLog(models.Model):
    """One sending attempt. Powers the history table (additional feature)."""

    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Submitted to provider"
        FAILED = "failed", "Failed"

    phone = models.CharField(max_length=20)
    message = models.TextField()
    status = models.CharField(max_length=10, choices=Status.choices)
    detail = models.CharField(max_length=255, blank=True)
    batch_id = models.CharField(max_length=64, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.phone} ({self.status})"
