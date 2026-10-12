from django.shortcuts import render
from django.http import HttpResponse
from .forms import UserForm
from django.shortcuts import redirect
from .models import User
from django.contrib import messages
# Create your views here.
def registerUser(request):
    if request.method == 'POST':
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