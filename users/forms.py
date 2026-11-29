from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from users.models import User
from django import forms

class UserRegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['email', 'username', 'phone', 'avatar', 'country', 'password1', 'password2']


class UserLoginForm(AuthenticationForm):
    username = forms.EmailField(label='Email')