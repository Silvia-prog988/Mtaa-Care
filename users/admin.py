from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ('MtaaCare Information', {
            'fields': (
                'full_name',
                'phone_number',
                'county',
                'sub_county',
                'ward',
                'estate',
                'latitude',
                'longitude',
                'role',
                'is_verified',
            )
        }),
    )
    list_display = (
        'mtaa_id',
        'username',
        'full_name',
        'email',
        'role',
        'county',
        'is_verified',
        'is_active',
    )

    list_filter = (
        'role',
        'county',
        'is_verified',
        'is_active',
    )

    search_fields = (
        'mtaa_id',
        'username',
        'full_name',
        'email',
        'phone_number',
    )

    ordering = ('username',)

 
