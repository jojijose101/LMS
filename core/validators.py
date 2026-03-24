import os
from rest_framework.exceptions import ValidationError


def validate_file_extension(file, allowed_extensions):
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in allowed_extensions:
        raise ValidationError(f"Unsupported file type: {ext}")


def validate_file_size(file, max_mb=20):
    if file.size > max_mb * 1024 * 1024:
        raise ValidationError(f"File size exceeds {max_mb} MB.")