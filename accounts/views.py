from django.shortcuts import render
from django.http import HttpResponse
from .forms import UserForm
from django.shortcuts import redirect
from .models import User, UserProfile
from django.contrib import messages, auth
from vendor.forms import VendorForm
from django.views.decorators.csrf import ensure_csrf_cookie
from .utils import detectUser
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import PermissionDenied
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
        print(request.POST)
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
        return redirect('dashboard')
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
            user_profile = UserProfile.objects.get(user=user)
            vendor.user_profile = user_profile
            vendor.save()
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
