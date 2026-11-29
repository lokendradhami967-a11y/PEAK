from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import ContactMessage, Order


class SignUpForm(UserCreationForm):
    """Registration form capturing username, unique email, and password confirmation."""

    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('username', 'email')

    def clean_email(self):
        # Normalize email casing and reject duplicate registrations
        email = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        # Persist the validated email onto the newly created User record
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user


class CheckoutForm(forms.ModelForm):
    """Shipping address and payment method selection form for checkout."""

    class Meta:
        model = Order
        fields = (
            'full_name',
            'email',
            'phone',
            'address',
            'city',
            'postal_code',
            'country',
            'payment_method',
        )
        widgets = {
            'address': forms.Textarea(attrs={'rows': 2}),
        }


class ContactForm(forms.ModelForm):
    """Concierge contact inquiry form stored in ContactMessage."""

    class Meta:
        model = ContactMessage
        fields = ('name', 'email', 'subject', 'message')
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
        }
