import os
from django.core.exceptions import ValidationError

# Allowed file extensions
ALLOWED_EXTENSIONS = [".csv", ".xlsx", ".xls"]

# Max file size in MB
MAX_FILE_SIZE_MB = 10


def validate_call_log_file(file):
    """
    Validates uploaded call log files.
    Supports CSV and Excel formats.
    """

    # Validate extension
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            "Unsupported file format. "
            "Please upload a CSV or Excel file (.csv, .xlsx, .xls)."
        )

    # Validate file size
    max_bytes = MAX_FILE_SIZE_MB * 1024 * 1024
    if file.size > max_bytes:
        raise ValidationError(
            f"File size exceeds {MAX_FILE_SIZE_MB}MB limit."
        )
