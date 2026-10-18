from django import forms
from .models import Vendor

class VendorForm(forms.ModelForm):
    # password = forms.CharField(widget=forms.PasswordInput())
    # confirm_Password = forms.CharField(widget=forms.PasswordInput())
    class Meta:
        model = Vendor
        fields = ['vendor_name','vendor_license']

    # def clean(self):
    #     cleaned_data = super(UserForm, self).clean()
    #     password = cleaned_data.get('password')
    #     confirm_Password = cleaned_data.get('confirm_Password')

    #     if password != confirm_Password:
    #         raise forms.ValidationError("Password Does Not Match!")