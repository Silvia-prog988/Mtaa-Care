import secrets

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class ResidentRegistrationForm(forms.ModelForm):

    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput,
        validators=[validate_password]
    )

    password2 = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput
    )

    class Meta:
        model = User
        fields = [
            'full_name',
            'email',
            'phone_number',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Phone number is compulsory for residents.
        self.fields['phone_number'].required = True

        # Email is optional.
        self.fields['email'].required = False

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()

        print("EMAIL RECEIVED:", repr(email))
        print("EMAIL EXISTS:", User.objects.filter(email__iexact=email).exists())

        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )

        return email

    def clean_phone_number(self):
        phone = self.cleaned_data['phone_number'].strip()

        # Convert local Kenyan format to international format.
        if phone.startswith('0'):
            phone = '+254' + phone[1:]

        if User.objects.filter(phone_number=phone).exists():
            raise forms.ValidationError(
                "An account with this phone number already exists."
            )

        return phone

    def clean(self):
        cleaned_data = super().clean()

        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error(
                'password2',
                "The passwords do not match."
            )

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)

        # Generate an internal username automatically.
        user.username = f"resident_{secrets.token_hex(8)}"

        user.set_password(self.cleaned_data['password1'])

        # Public registration only creates resident accounts.
        user.role = 'RESIDENT'
        user.is_verified = False

        if commit:
            user.save()

        return user

