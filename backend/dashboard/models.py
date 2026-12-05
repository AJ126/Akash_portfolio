from django.db import models
from django.utils import timezone


class JobApplication(models.Model):
    class Status(models.TextChoices):
        APPLIED = "applied", "Applied"
        RESPONSE_RECEIVED = "response_received", "Response received"
        INTERVIEW = "interview", "Interview"
        OFFER = "offer", "Offer"
        REJECTED = "rejected", "Rejected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    company_name = models.CharField(max_length=200)
    job_title = models.CharField(max_length=200)
    applied_date = models.DateField(default=timezone.localdate)
    status = models.CharField(
        max_length=24,
        choices=Status.choices,
        default=Status.APPLIED,
    )
    response_details = models.TextField(blank=True)
    hr_name = models.CharField(max_length=150, blank=True)
    hr_phone = models.CharField(max_length=32, blank=True)
    hr_email = models.EmailField(blank=True)
    job_posting_url = models.URLField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-applied_date", "-created_at"]

    def __str__(self):
        return f"{self.company_name} — {self.job_title}"
