import re

from django.core.exceptions import ValidationError


class StrongPasswordValidator:
    """Require at least 8 characters with an uppercase letter, a lowercase
    letter and a digit.

    Listed in AUTH_PASSWORD_VALIDATORS, so Django applies it on the server
    whenever a password is validated (sign-up form, createsuperuser, ...).
    The same rule is expressed in the browser by the `pattern` attribute of
    the sign-up form.
    """

    min_length = 8

    def validate(self, password, user=None):
        errors = []
        if len(password) < self.min_length:
            errors.append(
                ValidationError(
                    "Password must contain at least %(min_length)d characters.",
                    code="password_too_short",
                    params={"min_length": self.min_length},
                )
            )
        if not re.search(r"[A-Z]", password):
            errors.append(
                ValidationError(
                    "Password must contain at least one uppercase letter.",
                    code="password_no_upper",
                )
            )
        if not re.search(r"[a-z]", password):
            errors.append(
                ValidationError(
                    "Password must contain at least one lowercase letter.",
                    code="password_no_lower",
                )
            )
        if not re.search(r"[0-9]", password):
            errors.append(
                ValidationError(
                    "Password must contain at least one digit.",
                    code="password_no_digit",
                )
            )
        if errors:
            raise ValidationError(errors)

    def get_help_text(self):
        return (
            "Use at least 8 characters with an uppercase letter, "
            "a lowercase letter and a number."
        )
