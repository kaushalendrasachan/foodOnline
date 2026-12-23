from django import forms
from .models import User, UserProfile
from .validators import allow_only_image_validator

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



class UserProfileForm(forms.ModelForm):
    address = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Start Typing....', 'required':'required'}))
    profile_Picture = forms.FileField(widget=forms.FileInput(attrs={'class': 'btn btn-info'}), validators=[allow_only_image_validator])
    cover_Photo = forms.FileField(widget=forms.FileInput(attrs={'class': 'btn btn-info'}), validators=[allow_only_image_validator])

    # latitude = forms.CharField(widget=forms.TextInput(attrs={'readonly': 'readonly'}))
    # longitude = forms.CharField(widget=forms.TextInput(attrs={'readonly': 'readonly'}))
    class Meta:
        model = UserProfile
        fields = [
            'profile_Picture',
            'cover_Photo',
            'address',
            'country',
            'state',
            'city',
            'pin_Code',
            'latitude',
            'longitude',
        ]

    def __init__(self, *args, **kwargs):
        super(UserProfileForm, self).__init__(*args, **kwargs)
        for field in self.fields:
            if field == 'latitude' or field == 'longitude':
                self.fields[field].widget.attrs['readonly'] = 'readonly'



class UserInfoForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_Name','last_Name','phone_Number']
