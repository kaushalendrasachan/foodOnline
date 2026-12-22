from django import forms
from .models import Vendor, OpeningHour
from accounts.validators import allow_only_image_validator

class VendorForm(forms.ModelForm):
    # password = forms.CharField(widget=forms.PasswordInput())
    # confirm_Password = forms.CharField(widget=forms.PasswordInput())
    vendor_license = forms.FileField(widget=forms.FileInput(attrs={'class': 'btn btn-info'}), validators=[allow_only_image_validator])
    class Meta:
        model = Vendor
        fields = ['vendor_name','vendor_license']

    # def clean(self):
    #     cleaned_data = super(UserForm, self).clean()
    #     password = cleaned_data.get('password')
    #     confirm_Password = cleaned_data.get('confirm_Password')

    #     if password != confirm_Password:
    #         raise forms.ValidationError("Password Does Not Match!")


class OpeningHourForm(forms.ModelForm):
    class Meta:
        model = OpeningHour
        fields = ['day', 'from_hour', 'to_hour', 'is_closed']