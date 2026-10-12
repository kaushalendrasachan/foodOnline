from django import forms
from .models import User

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput())
    confirm_Password = forms.CharField(widget=forms.PasswordInput())
    class Meta:
        model = User
        fields = ['first_Name','last_Name','userName','email','phone_Number','password']

    def clean(self):
        cleaned_data = super(UserForm, self).clean()
        password = cleaned_data.get('password')
        confirm_Password = cleaned_data.get('confirm_Password')

        if password != confirm_Password:
            raise forms.ValidationError("Password Does Not Match!")