import re
from django.core.exceptions import ValidationError


class CustomPasswordValidator:
    def validate(self, password, user=None):

        errors = []

        if len(password) > 16:
            errors.append("Mật khẩu tối đa 16 ký tự.")

        if not re.search(r'[A-Z]', password):
            errors.append("Thiếu chữ hoa.")

        if not re.search(r'[0-9]', password):
            errors.append("Thiếu số.")

        if not re.search(r'[!@#$%^&*(),.?{}|<>]', password):
            errors.append("Thiếu ký tự đặc biệt.")

        if errors:
            raise ValidationError(errors)

    def get_help_text(self):
        return "Mật khẩu phải có 8-16 ký tự, gồm chữ hoa, số và ký tự đặc biệt."