from django.contrib.auth.models import User
from django.db import models


class CycleProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="cycle_profile")
    age_group = models.CharField(max_length=24, default="18-24")
    baseline_cycle_length = models.PositiveSmallIntegerField(default=28)
    baseline_period_length = models.PositiveSmallIntegerField(default=5)

    def __str__(self) -> str:
        return f"{self.user.username} ({self.baseline_cycle_length}d)"


class PeriodLog(models.Model):
    FLOW_CHOICES = [
        ("light", "Light"),
        ("medium", "Medium"),
        ("heavy", "Heavy"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="period_logs")
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    flow_intensity = models.CharField(max_length=12, choices=FLOW_CHOICES, default="medium")
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["start_date", "id"]

    def __str__(self) -> str:
        return f"{self.user.username}: {self.start_date}"


class SymptomLog(models.Model):
    DAILY_FLOW_CHOICES = [
        ("none", "None"),
        ("spotting", "Spotting"),
        ("light", "Light"),
        ("medium", "Medium"),
        ("heavy", "Heavy"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="symptom_logs")
    log_date = models.DateField()
    flow_level = models.CharField(max_length=12, choices=DAILY_FLOW_CHOICES, default="none")
    pain_level = models.PositiveSmallIntegerField(default=1)
    energy_level = models.PositiveSmallIntegerField(default=3)
    mood = models.CharField(max_length=40, default="Calm")
    symptoms_json = models.JSONField(default=list)
    notes = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-log_date", "-id"]

    def __str__(self) -> str:
        return f"{self.user.username}: {self.log_date} (Pain {self.pain_level}/5)"
