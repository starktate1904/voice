from django import forms
from django.core.exceptions import ValidationError

from .validators import validate_call_log_file


class CallLogUploadForm(forms.Form):
    file = forms.FileField(
        label="Upload Call Log File",
        help_text=(
            "Accepted formats: CSV, PDF, Excel (.xls, .xlsx), TSV. "
            "Required columns: calling_number, called_number, date, duration."
        ),
        widget=forms.ClearableFileInput(
            attrs={
                "class": "form-control",
                "accept": ".csv,.xls,.xlsx,.tsv,.pdf"
            }
        ),
    )

    def clean_file(self):
        file = self.cleaned_data.get("file")

        if not file:
            raise ValidationError("No file was uploaded.")

        try:
            validate_call_log_file(file)
        except ValueError as e:
            raise ValidationError(str(e))

        return file
