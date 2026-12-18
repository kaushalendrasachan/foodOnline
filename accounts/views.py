from django.shortcuts import render
from django.http import HttpResponse
from .forms import UserForm
from django.shortcuts import redirect
from .models import User, UserProfile
from django.contrib import messages, auth
from vendor.forms import VendorForm
from django.views.decorators.csrf import ensure_csrf_cookie
from .utils import detectUser, send_varification_email
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.tokens import default_token_generator
from vendor.models import Vendor
from django.template.defaultfilters import slugify

# Create your views here.

#  Restrict the vendor from accessing the customer
def check_role_vendor(user):
    if user.role == 1:
        return True
    else:
        raise PermissionDenied
#  Restrict the customer from accessing the vendor 
def check_role_customer(user):
    if user.role == 2:
        return True
    else:
        raise PermissionDenied
 
def registerUser(request):
    if request.user.is_authenticated:
        messages.warning(request, 'You Are Already logged in!')
        return redirect('dashboard')
    elif request.method == 'POST':
        # print(request.POST)
        form = UserForm(request.POST)
        # create the user using the form
        if form.is_valid():
            # password = form.cleaned_data['password']
            # user = form.save(commit=False)
            # user.set_password(password)
            # user.role = User.CUSTOMER
            # user.save()


            # create the user using create_user method 
            first_Name = form.cleaned_data['first_Name']
            last_Name = form.cleaned_data['last_Name']
            userName = form.cleaned_data['userName']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = User.objects.create_user(first_Name=first_Name, last_Name=last_Name, userName=userName, email=email, password=password)
            user.role = User.CUSTOMER
            user.save()

            # send varification email
            mail_subject = 'Please Activate Your Account'
            email_template = 'accounts/emails/account_verification_email.html'
            send_varification_email(request, user, mail_subject, email_template)
            messages.success(request, 'Your Account Has Been Registered Successfully.')
            return redirect('registerUser')
    else:
        form = UserForm()
    context = {
        'form':form,
    }
    return render(request, 'accounts/registerUser.html',context)



def registerVendor(request):
    if request.user.is_authenticated:
        messages.warning(request, 'You Are Already logged in!')
        return redirect('myAccount')
    elif request.method == 'POST':
        # store the data and create the user 
        form = UserForm(request.POST)
        v_form = VendorForm(request.POST, request.FILES)
        if form.is_valid() and v_form.is_valid:
            first_Name = form.cleaned_data['first_Name']
            last_Name = form.cleaned_data['last_Name']
            userName = form.cleaned_data['userName']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = User.objects.create_user(first_Name=first_Name, last_Name=last_Name, userName=userName, email=email, password=password)
            user.role = User.VENDOR
            user.save()
            vendor = v_form.save(commit=False)
            vendor.user = user
            vendor_name = v_form.cleaned_data['vendor_name']
            vendor.vendor_slug = slugify(vendor_name)+'-'+str(user.id)
            user_profile = UserProfile.objects.get(user=user)
            vendor.user_profile = user_profile
            vendor.save()


            # send varification email
            mail_subject = 'Please Activate Your Account'
            email_template = 'accounts/emails/account_verification_email.html'
            send_varification_email(request, user, mail_subject, email_template)

            messages.success(request, 'Your Account Has Been Registered Successfully! Please Wait for the Approval.')
            return redirect('registerVendor')
        else:
            print("invalid form")
            print(form.errors)
    else:
        form = UserForm()
        v_form = VendorForm()

    context = {
        'form':form,
        'v_form':v_form,
    }
    return render(request, 'accounts/registerVendor.html',context)



def activate(request, uidb64, token):
    # Activate the user by setting the is_active status
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User._default_manager.get(pk=uid)
    except(TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        messages.success(request, 'congratulation! Your Account is Activated.')
        return redirect('myAccount')
    else:
        messages.error(request, 'Invalid Activation link')
        return redirect('myAccount')





@ensure_csrf_cookie
def login(request):
    if request.user.is_authenticated:
        messages.warning(request, 'You Are Already logged in!')
        return redirect('myAccount')
    elif request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']

        user = auth.authenticate(email=email, password=password)
        if user is not None:
            auth.login(request, user)
            messages.success(request, 'You are now Logged in.')
            return redirect('myAccount')
        else:
            messages.error(request, 'Invalid login credentials')
            return redirect('login')
    return render(request, 'accounts/login.html')



def logout(request):
    auth.logout(request)
    messages.info(request, 'You are Logged Out.')
    return redirect('login')

@login_required(login_url='login')
def myAccount(request):
    user = request.user
    redirectUrl = detectUser(user)
    return redirect(redirectUrl)

@login_required(login_url='login')
@user_passes_test(check_role_customer)
def custDashboard(request):
    return render(request, 'accounts/custDashboard.html')



@login_required(login_url='login')
@user_passes_test(check_role_vendor)
def vendorDashboard(request):
    return render(request, 'accounts/vendorDashboard.html')


def forgot_password(request):
    if request.method == 'POST':
        email = request.POST['email']

        if User.objects.filter(email=email).exists():
            user = User.objects.get(email__exact=email)

            # send reset password email
            mail_subject = 'Reset Your Password'
            email_template = 'accounts/emails/reset_password_email.html'
            send_varification_email(request, user, mail_subject, email_template)
            messages.success(request, 'Password Reset link Has Been sent to your email address.')
            return redirect('login')
        else:
            messages.error(request, 'Password Reset link Has Been failed, Account Does Not Exist.')
            return redirect('forgot_password')
    return render(request, 'accounts/forgot_password.html')


def reset_password_validate(request, uidb64, token):
    # validate the user and decoding the token and user Primary Key
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User._default_manager.get(pk=uid)
    except(TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None


    if user is not None and default_token_generator.check_token(user, token):
        request.session['uid'] = uid
        messages.info(request, 'Please reset your password')
        return redirect('reset_password')
    else:
        messages.error(request, 'This link Has been Expired!')
        return redirect('myAccount')


def reset_password(request):
    if request.method == 'POST':
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password == confirm_password:
            pk = request.session.get('uid')
            user = User.objects.get(pk=pk)
            user.set_password(password)
            user.is_active = True
            user.save()
            messages.success(request, 'Password Reset Successful.')
            return redirect('login')
        else:
            messages.error(request, 'Password Do not Match!')
            return redirect('reset_password')
    return render(request, 'accounts/reset_password.html')
