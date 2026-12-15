
import uuid

from django.conf import settings
from django.db import models


class Report(models.Model):

    # Community issue categories
    CATEGORY_CHOICES = [
        ('ROAD', 'Road Damage'),
        ('WATER', 'Water Supply Issue'),
        ('WASTE', 'Garbage and Waste Management'),
        ('DRAINAGE', 'Blocked Drainage '),
        ('POWER', 'Power Outage'),
        ('OTHER', 'Other'),
    ]

    # Report progress
    STATUS_CHOICES = [
        ('SUBMITTED', 'Submitted'),
        ('REVIEWING', 'Under Review'),
        ('ASSIGNED', 'Assigned'),
        ('IN_PROGRESS', 'In Progress'),
        ('RESOLVED', 'Resolved'),
        ('REJECTED', 'Rejected'),
    ]

    # Issue urgency
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent'),
    ]

    # Unique report reference
    report_id = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True
    )

    # Resident who submitted the report
    resident = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='reports'
    )

    # Response team assigned to handle the report
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_reports',
        limit_choices_to={'role': 'TEAM'}
    )

    # Issue details
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES
    )

    title = models.CharField(max_length=200)

    other_issue = models.CharField(
        max_length=150,
        blank=True
    )

    description = models.TextField()

    # Optional photographic evidence
    image = models.ImageField(
        upload_to='reports/',
        blank=True,
        null=True
    )

    # Location of the reported incident
    county = models.CharField(max_length=100)

    sub_county = models.CharField(
        max_length=100,
        blank=True
    )

    ward = models.CharField(max_length=100)

    estate = models.CharField(
        max_length=150,
        blank=True
    )

    county_location = models.ForeignKey(
        'County',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports'
    )

    constituency_location = models.ForeignKey(
        'Constituency',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports'
    )

    ward_location = models.ForeignKey(
        'Ward',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports'
    )

    # Optional GPS coordinates
    latitude = models.DecimalField(
        max_digits=12,
        decimal_places=8,
        null=True,
        blank=True
    )

    longitude = models.DecimalField(
        max_digits=13,
        decimal_places=8,
        null=True,
        blank=True
    )

    # Report management
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SUBMITTED'
    )

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='MEDIUM'
    )

    # AI-generated recommendations
    ai_category = models.CharField(
        max_length=100,
        blank=True
    )

    ai_urgency = models.CharField(
        max_length=100,
        blank=True
    )

    ai_analysis = models.TextField(blank=True)

    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):

        from ai_services.classifier import classify_report

        is_new = self._state.adding

        # Run AI classification only when creating a new report
        if is_new:
            result = classify_report(self.description)

            self.ai_category = result['category']
            self.ai_urgency = result['urgency']
            self.ai_analysis = (
                result['explanation'] + ' ' +
                result['urgency_explanation']
            )

        # Get the previous status before saving
        old_status = None

        if not is_new:
            old_status = Report.objects.filter(
                pk=self.pk
            ).values_list('status', flat=True).first()

        # Save the report
        super().save(*args, **kwargs)

        # Record an update when the status changes
        if old_status is not None and old_status != self.status:
            ReportUpdate.objects.create(
                report=self,
                previous_status=old_status,
                new_status=self.status,
                comment=(
                    f'Status changed from {old_status} to {self.status}'
                )
            )

    def __str__(self):
        return self.title


class ReportUpdate(models.Model):

    report = models.ForeignKey(
        Report,
        on_delete=models.CASCADE,
        related_name='updates'
    )

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    previous_status = models.CharField(
        max_length=20,
        blank=True
    )

    new_status = models.CharField(
        max_length=20,
        choices=Report.STATUS_CHOICES
    )

    comment = models.TextField(blank=True)

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.report.title}: {self.new_status}'


class County(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True
    )

    def __str__(self):
        return self.name


class Constituency(models.Model):

    county = models.ForeignKey(
        County,
        on_delete=models.CASCADE,
        related_name='constituencies'
    )

    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ('county', 'name')

    def __str__(self):
        return f'{self.name} - {self.county.name}'


class Ward(models.Model):

    constituency = models.ForeignKey(
        Constituency,
        on_delete=models.CASCADE,
        related_name='wards',
        null=True,
        blank=True
    )

    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ('constituency', 'name')

    def __str__(self):
        constituency_name = (
            self.constituency.name
            if self.constituency
            else 'No constituency'
        )
        return f'{self.name} - {constituency_name}'
