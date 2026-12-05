from django import forms

from portfolio.models import Project

from .models import JobApplication


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = [
            "name",
            "description",
            "project_link",
            "start_date",
            "end_date",
            "technologies",
            "featured",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
            "technologies": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_technologies(self):
        technologies = self.cleaned_data["technologies"]
        if not isinstance(technologies, list) or any(
            not isinstance(technology, str) for technology in technologies
        ):
            raise forms.ValidationError("Enter technologies as a JSON list of names.")
        return technologies

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        if start_date and end_date and end_date < start_date:
            self.add_error("end_date", "End date cannot be before the start date.")
        return cleaned_data


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = [
            "company_name",
            "job_title",
            "applied_date",
            "status",
            "response_details",
            "hr_name",
            "hr_phone",
            "hr_email",
            "job_posting_url",
            "notes",
        ]
        widgets = {
            "applied_date": forms.DateInput(attrs={"type": "date"}),
            "response_details": forms.Textarea(attrs={"rows": 4}),
            "notes": forms.Textarea(attrs={"rows": 4}),
        }


class GmailComposeForm(forms.Form):
    recipient = forms.EmailField(label="To")
    subject = forms.CharField(max_length=255)
    body = forms.CharField(widget=forms.Textarea(attrs={"rows": 10}))
    thread_id = forms.RegexField(
        regex=r"^[A-Za-z0-9_-]+$",
        required=False,
        widget=forms.HiddenInput,
    )
    in_reply_to = forms.CharField(
        max_length=998,
        required=False,
        widget=forms.HiddenInput,
    )
    references = forms.CharField(
        max_length=2000,
        required=False,
        widget=forms.HiddenInput,
    )

    def clean(self):
        cleaned_data = super().clean()
        for field in ("subject", "in_reply_to", "references"):
            value = cleaned_data.get(field)
            if value and ("\r" in value or "\n" in value):
                self.add_error(field, "Line breaks are not allowed in email headers.")
        return cleaned_data
