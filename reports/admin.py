from django.contrib import admin
from .models import Report,ReportUpdate,County,Constituency,Ward


class ReportUpdateInline(admin.TabularInline):
    model = ReportUpdate
    extra = 1

    fields = (
        'previous_status',
        'new_status',
        'comment',
        'updated_by',
    )
@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    inlines = [ReportUpdateInline]
    list_display = ('title', 'category','resident','county','ward', 'status', 'priority','created_at',)
    list_filter = ('category', 'status', 'priority', 'county', 'ward','assigned_to',)
    search_fields = ('title', 'description','county', 'ward', 'estate', )
    readonly_fields = (
    'report_id',
    'created_at',
    'updated_at',
    'ai_category',
    'ai_urgency',
    'ai_analysis',
)
    def save_model(self, request, obj, form, change):

        old_status = None

        if change:
            old_status = Report.objects.filter(
                pk=obj.pk
            ).values_list('status', flat=True).first()

        super().save_model(request, obj, form, change)

        if old_status is not None and old_status != obj.status:
            update = ReportUpdate.objects.filter(
                report=obj,
                previous_status=old_status,
                new_status=obj.status
            ).order_by('-created_at').first()

            if update:
                update.updated_by = request.user
                update.save(update_fields=['updated_by'])

# Register your models here.
@admin.register(ReportUpdate)
class ReportUpdateAdmin(admin.ModelAdmin):

    list_display = (
        'report',
        'previous_status',
        'new_status',
        'updated_by',
        'created_at',
    )

    list_filter = (
        'new_status',
        'created_at',
    )

    search_fields = (
        'report__title',
        'comment',
    )

    readonly_fields = ('created_at',)

@admin.register(County)
class CountyAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Constituency)
class ConstituencyAdmin(admin.ModelAdmin):
    list_display = ('name', 'county')
    list_filter = ('county',)
    search_fields = ('name', 'county__name')


@admin.register(Ward)
class WardAdmin(admin.ModelAdmin):
    list_display = ('name', 'constituency')
    list_filter = ('constituency__county', 'constituency')
    search_fields = ('name', 'constituency__name')