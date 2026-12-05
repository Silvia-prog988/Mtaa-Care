#universally unique identifier to generate unique mtaa_id for each user
import secrets
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator

# Create  models here.
class User(AbstractUser):
    REQUIRED_FIELDS = ['email', 'full_name']

    ROLE_CHOICES = [
        ('RESIDENT', 'Resident'),
        ('ADMIN', 'Administrator'),
        ('TEAM', 'Response Team'),
    ]
     # Automatically generated MtaaCare identification number
    mtaa_id = models.CharField(
        max_length=9,
        unique=True,
        editable=False,
        blank=True
    )
    #personal information
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(
    max_length=13,
    null=True,
    blank=True,
    validators=[
        RegexValidator(
            regex=r'^(\+254|0)(7|1)[0-9]{8}$',
            message='Enter a valid Kenyan phone number, e.g. 0712345678 or +254712345678.'
        )
    ]
)
    email = models.EmailField(blank=True)
    
    # Administrative location
    county = models.CharField(max_length=100, blank=True)
    sub_county = models.CharField(max_length=100, blank=True)
    ward = models.CharField(max_length=100, blank=True)
    estate = models.CharField(max_length=150, blank=True)

    # Optional GPS coordinates
    latitude = models.DecimalField(
        max_digits=9, decimal_places=6, null=True, blank=True
    )
    longitude = models.DecimalField(
        max_digits=10, decimal_places=6, null=True, blank=True
    )
    # Account role and verification
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='RESIDENT'
    )
#account verification status
    is_verified = models.BooleanField(default=False)
#automatically generate a unique mtaa_id for each user upon saving
    def save(self, *args, **kwargs):
        if not self.mtaa_id:
           while True:
            new_id = f"MT-{secrets.randbelow(1000000):06d}"

            if not User.objects.filter(mtaa_id=new_id).exists():
                self.mtaa_id = new_id
                break

        super().save(*args, **kwargs)
    def __str__(self):
        return self.username
    