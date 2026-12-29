from django.core.exceptions import ValidationError


MAX_PUBLIC_IMAGE_BYTES = 10 * 1024 * 1024


def validate_public_image_size(upload):
    """Keep staff-uploaded public course/pathway artwork within a safe limit."""
    if upload.size > MAX_PUBLIC_IMAGE_BYTES:
        raise ValidationError("Public learning images must be 10 MB or smaller.")
