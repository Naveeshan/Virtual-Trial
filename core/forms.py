from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Order, Review, Product, Category

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control rounded-pill px-4 bg-dark text-light border-secondary'})


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control rounded-pill px-4 bg-dark text-light border-secondary'})


class CheckoutForm(forms.ModelForm):
    card_number = forms.CharField(max_length=19, required=True, label="Card Number", widget=forms.TextInput(attrs={
        'placeholder': 'XXXX XXXX XXXX XXXX', 'class': 'form-control bg-dark text-light border-secondary'
    }))
    card_expiry = forms.CharField(max_length=5, required=True, label="Expiration Date (MM/YY)", widget=forms.TextInput(attrs={
        'placeholder': 'MM/YY', 'class': 'form-control bg-dark text-light border-secondary'
    }))
    card_cvv = forms.CharField(max_length=3, required=True, label="CVV", widget=forms.PasswordInput(attrs={
        'placeholder': '***', 'class': 'form-control bg-dark text-light border-secondary'
    }))

    class Meta:
        model = Order
        fields = ['full_name', 'email', 'address', 'city', 'zip_code']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-control bg-dark text-light border-secondary', 'placeholder': 'John Doe'}),
            'email': forms.EmailInput(attrs={'class': 'form-control bg-dark text-light border-secondary', 'placeholder': 'john@example.com'}),
            'address': forms.TextInput(attrs={'class': 'form-control bg-dark text-light border-secondary', 'placeholder': '123 Main St'}),
            'city': forms.TextInput(attrs={'class': 'form-control bg-dark text-light border-secondary', 'placeholder': 'New York'}),
            'zip_code': forms.TextInput(attrs={'class': 'form-control bg-dark text-light border-secondary', 'placeholder': '10001'}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(choices=[(i, f"{i} Stars") for i in range(5, 0, -1)], attrs={'class': 'form-select bg-dark text-light border-secondary'}),
            'comment': forms.Textarea(attrs={'class': 'form-control bg-dark text-light border-secondary', 'rows': 3, 'placeholder': 'Write your product review here...'}),
        }


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'category', 'brand', 'image', 'tryon_image', 'tryon_type', 'stock', 'featured']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control bg-dark text-light border-secondary'}),
            'description': forms.Textarea(attrs={'class': 'form-control bg-dark text-light border-secondary', 'rows': 3}),
            'price': forms.NumberInput(attrs={'class': 'form-control bg-dark text-light border-secondary', 'step': '0.01'}),
            'category': forms.Select(attrs={'class': 'form-select bg-dark text-light border-secondary'}),
            'brand': forms.TextInput(attrs={'class': 'form-control bg-dark text-light border-secondary'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control bg-dark text-light border-secondary'}),
            'tryon_image': forms.ClearableFileInput(attrs={'class': 'form-control bg-dark text-light border-secondary'}),
            'tryon_type': forms.Select(attrs={'class': 'form-select bg-dark text-light border-secondary'}),
            'stock': forms.NumberInput(attrs={'class': 'form-control bg-dark text-light border-secondary'}),
            'featured': forms.CheckboxInput(attrs={'class': 'form-check-input bg-dark border-secondary'}),
        }
