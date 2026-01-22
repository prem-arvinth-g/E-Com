from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

class CustomUserForm(UserCreationForm):
    class Meta:
        model=User
        fields=['username','email','password1','password2']

class CustomAuthForm(AuthenticationForm):
    class Meta:
        model=User
        fields=['username','password']