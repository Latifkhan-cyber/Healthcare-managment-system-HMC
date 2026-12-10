from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from django import forms
from .models import User


# ─── Validators ──────────────────────────────────────────────────────────────

def validate_phone(value):
    """Accept Pakistani mobile numbers: 03XX-XXXXXXX or +923XXXXXXXXX or 11 digits."""
    import re
    cleaned = re.sub(r'[\s\-]', '', value)   # strip spaces and dashes
    pattern = r'^(\+92|0092|0)[0-9]{10}$'
    if not re.match(pattern, cleaned):
        raise ValidationError(
            'Enter a valid Pakistani phone number, e.g. 0300-1234567 or +923001234567'
        )


# ─── Patient Sign-Up Form ─────────────────────────────────────────────────────

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'you@example.com',
            'autocomplete': 'email',
        }),
        error_messages={
            'invalid': 'Enter a valid email address (e.g. name@example.com).',
            'required': 'Email address is required.',
        }
    )

    phone = forms.CharField(
        required=True,
        validators=[validate_phone],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '0300-1234567',
            'type': 'tel',
            'maxlength': '15',
            'autocomplete': 'tel',
        }),
        error_messages={
            'required': 'Phone number is required.',
        }
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'phone',
                  'gender', 'date_of_birth', 'address')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Mark required fields
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True

        for field_name, field in self.fields.items():
            existing = field.widget.attrs.get('class', '')
            if 'form-control' not in existing:
                field.widget.attrs['class'] = (existing + ' form-control').strip()

            if field_name == 'date_of_birth':
                field.widget.attrs['type'] = 'date'

            placeholders = {
                'username':       'Choose a username (letters, numbers, _)',
                'first_name':     'First name',
                'last_name':      'Last name',
                'address':        'Your address (optional)',
            }
            if field_name in placeholders:
                field.widget.attrs['placeholder'] = placeholders[field_name]

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError('This email address is already registered.')
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError('This username is already taken.')
        return username


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'phone', 'role')


class StaffCreationForm(UserCreationForm):
    """Form for admin to create staff accounts (Receptionist / Doctor)."""

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'staff@clinic.com',
            'autocomplete': 'email',
        }),
        error_messages={
            'invalid': 'Enter a valid email address.',
            'required': 'Email address is required.',
        }
    )

    phone = forms.CharField(
        required=False,
        validators=[validate_phone],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '0300-1234567',
            'type': 'tel',
            'maxlength': '15',
        }),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email', 'phone', 'first_name', 'last_name',
                  'gender', 'role', 'specialization', 'consultation_fee')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Limit role choices to staff roles only
        self.fields['role'].choices = [
            ('DOCTOR', 'Doctor'),
            ('RECEPTIONIST', 'Receptionist'),
        ]
        for field_name, field in self.fields.items():
            existing = field.widget.attrs.get('class', '')
            if 'form-control' not in existing:
                field.widget.attrs['class'] = (existing + ' form-control').strip()
            placeholders = {
                'username':          'Choose a username',
                'first_name':        'First name',
                'last_name':         'Last name',
                'specialization':    'e.g., Gynecology, Pediatrics',
                'consultation_fee':  '500.00',
            }
            if field_name in placeholders:
                field.widget.attrs['placeholder'] = placeholders[field_name]
        self.fields['specialization'].required = False
        self.fields['consultation_fee'].required = False
