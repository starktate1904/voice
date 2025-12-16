from django.db import models
from django.contrib.auth.models import User


class CallLogUpload(models.Model):
    """
    Stores metadata about uploaded call logs.
    Raw call rows are processed via Pandas (not stored here).
    """

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("VALIDATING", "Validating"),
        ("PROCESSING", "Processing"),
        ("GENERATING", "Generating Report"),
        ("COMPLETED", "Completed"),
        ("FAILED", "Failed"),
    ]

    # -----------------------------
    # Ownership & File
    # -----------------------------
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="call_log_uploads"
    )

    file = models.FileField(upload_to="uploads/call_logs/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    # -----------------------------
    # Processing State
    # -----------------------------
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="PENDING"
    )

    # 🔥 Progress polling fields
    progress = models.PositiveSmallIntegerField(
        default=0,
        help_text="Processing progress percentage (0–100)"
    )

    status_message = models.CharField(
        max_length=255,
        blank=True,
        help_text="Human-readable processing status"
    )

    error_message = models.TextField(
        blank=True,
        null=True,
        help_text="Error details if processing failed"
    )

    # -----------------------------
    # Analysis Results (Summary)
    # -----------------------------
    total_calls = models.PositiveIntegerField(null=True, blank=True)
    total_minutes = models.FloatField(null=True, blank=True)

    most_called_number = models.CharField(max_length=20, blank=True)
    busiest_day = models.DateField(null=True, blank=True)

    # -----------------------------
    # Timestamps
    # -----------------------------
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Call Log Upload"
        verbose_name_plural = "Call Log Uploads"

    def __str__(self):
        return f"CallLog #{self.id} - {self.status}"

    # -----------------------------
    # Convenience Helpers
    # -----------------------------
    def mark_failed(self, message: str):
        self.status = "FAILED"
        self.progress = 0
        self.error_message = message
        self.status_message = "Processing failed"
        self.save(update_fields=[
            "status", "progress", "error_message", "status_message"
        ])

    def mark_completed(self):
        self.status = "COMPLETED"
        self.progress = 100
        self.status_message = "Report ready"
        self.save(update_fields=[
            "status", "progress", "status_message"
        ])
