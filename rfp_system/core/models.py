# core/models.py

from django.db import models


class RFP(models.Model):
    """
    Represents a Request for Proposal (RFP).
    Stores both the raw natural-language input and the AI-parsed structured version.
    """
    title = models.CharField(max_length=255)
    raw_description = models.TextField(help_text="Natural language description from the user")
    structured_data = models.JSONField(
        default=dict,
        help_text="AI-parsed structured data (e.g., items, budget, delivery days)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ("draft", "Draft"),
            ("sent", "Sent"),
            ("closed", "Closed"),
        ],
        default="draft"
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "RFP"
        verbose_name_plural = "RFPs"
        ordering = ["-created_at"]