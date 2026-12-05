
from django import forms
from .models import Report, County, Constituency, Ward


class ReportForm(forms.ModelForm):

    county_location = forms.ModelChoiceField(
        queryset=County.objects.all().order_by('name'),
        empty_label="Choose County"
    )

    constituency_location = forms.ModelChoiceField(
        queryset=Constituency.objects.none(),
        empty_label="Choose Constituency"
    )

    ward_location = forms.ModelChoiceField(
        queryset=Ward.objects.none(),
        empty_label="Choose Ward"
    )
    CATEGORY_HELP = {
        'ROAD': 'Potholes, damaged roads and broken bridges.',
        'WATER': 'Water leaks, pipe damage and water shortages.',
        'WASTE': 'Uncollected garbage and illegal dumping.',
        'DRAINAGE': 'Blocked drains, broken drainage and flooding.',
        'POWER': 'Power blackouts and electricity faults.',
        'OTHER': 'Any community problem not listed above.',
    }
    class Meta:
        model = Report

        fields = [
            'category',
            'other_issue',
            'title',
            'description',
            'image',
            'county_location',
            'constituency_location',
            'ward_location',
            'estate',
            'latitude',
            'longitude',

        ]
        widgets = {
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        county_id = self.data.get('county_location')
        constituency_id = self.data.get('constituency_location')

        if county_id:
            self.fields['constituency_location'].queryset = (
                Constituency.objects.filter(
                    county_id=county_id
                ).order_by('name')
            )

        if constituency_id:
            self.fields['ward_location'].queryset = (
                Ward.objects.filter(
                    constituency_id=constituency_id
                ).order_by('name')
            )
            self.fields['category'].help_text = (
            'Choose the category that best describes your community problem.'
        )
    def save(self, commit=True):
        report = super().save(commit=False)

        report.county = report.county_location.name
        report.sub_county = report.constituency_location.name
        report.ward = report.ward_location.name

        if commit:
            report.save()
            self.save_m2m()

        return report  
    def clean(self):
        cleaned_data = super().clean()

        category = cleaned_data.get('category')
        other_issue = cleaned_data.get('other_issue')

        if category == 'OTHER' and not other_issue:
            self.add_error(
                'other_issue',
                'Please describe the other issue.'
            )

        return cleaned_data
         