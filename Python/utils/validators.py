"""
Shared input-validation helpers for Khaata IQ's forms.

Each function either returns a cleaned value or raises
ValidationError with a message that's safe to show directly to the
user in a messagebox - keeps validation logic and error copy out of
the dialog widgets themselves.
"""


class ValidationError(Exception):
    """Raised for a user-facing input validation failure."""
    pass


def require_text(value, field_name):

    if value is None or not str(value).strip():
        raise ValidationError(f"{field_name} is required.")

    return str(value).strip()


def optional_text(value):

    return (value or "").strip()


def require_float(value, field_name, minimum=0):

    text = (value or "").strip()

    if text == "":
        text = str(minimum)

    try:
        number = float(text)
    except (TypeError, ValueError):
        raise ValidationError(f"{field_name} must be a valid number.")

    if number < minimum:
        raise ValidationError(f"{field_name} cannot be negative.")

    return number


def require_int(value, field_name, minimum=0):

    text = (value or "").strip()

    if text == "":
        text = str(minimum)

    try:
        number = int(float(text))
    except (TypeError, ValueError):
        raise ValidationError(f"{field_name} must be a whole number.")

    if number < minimum:
        raise ValidationError(f"{field_name} cannot be negative.")

    return number


def require_selection(value, field_name, valid_map):
    """
    Ensures `value` is a key that actually exists in `valid_map`
    (used for the Category/Supplier dropdowns) - guards against a
    stale or blank selection being saved as an invalid foreign key.
    """

    text = (value or "").strip()

    if text == "" or text not in valid_map:
        raise ValidationError(f"Please select a valid {field_name}.")

    return valid_map[text]
