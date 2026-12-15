
from rest_framework import serializers
from .models import Report, ReportUpdate
from users.models import User


class ReportUpdateSerializer(serializers.ModelSerializer):

    updated_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ReportUpdate
        fields = [
            'id',
            'previous_status',
            'new_status',
            'comment',
            'is_read',
            'created_at',
            'updated_by_name',
        ]

    def get_updated_by_name(self, obj):
        if obj.updated_by:
            return obj.updated_by.full_name
        return 'MtaaCare Team'


class ReportSerializer(serializers.ModelSerializer):

    updates = ReportUpdateSerializer(many=True, read_only=True)

    class Meta:
        model = Report

        fields = [
            'id',
            'report_id',
            'resident',
            'category',
            'title',
            'other_issue',
            'description',
            'image',
            'county',
            'sub_county',
            'ward',
            'estate',
            'latitude',
            'longitude',
            'status',
            'priority',
            'ai_category',
            'ai_urgency',
            'ai_analysis',
            'created_at',
            'updated_at',
            'updates',
        ]

        read_only_fields = [
            'id',
            'report_id',
            'resident',
            'status',
            'priority',
            'ai_category',
            'ai_urgency',
            'created_at',
            'updated_at',
            'updates',
        ]


class ReportStatusUpdateSerializer(serializers.ModelSerializer):

    comment = serializers.CharField(
        write_only=True,
        required=False,
        allow_blank=True
    )

    class Meta:
        model = Report
        fields = ['status', 'comment']

    def update(self, instance, validated_data):
        comment = validated_data.pop('comment', '')
        old_status = instance.status

        instance.status = validated_data.get('status', instance.status)
        instance.save()

        if instance.status != old_status:
            update = instance.updates.filter(
                previous_status=old_status,
                new_status=instance.status
            ).order_by('-created_at').first()

            if update:
                update.updated_by = self.context['request'].user

                if comment:
                    update.comment = comment

                update.save(update_fields=['updated_by', 'comment'])

        return instance


class ReportAssignmentSerializer(serializers.ModelSerializer):

    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role='TEAM')
    )

    class Meta:
        model = Report
        fields = ['assigned_to']
