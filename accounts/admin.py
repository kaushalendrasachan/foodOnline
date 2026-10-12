from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm

from .models import User, UserProfile


class CustomUserCreationForm(UserCreationForm):
    """Form used on the 'Add user' page of the admin."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('email', 'userName')  # password1/password2 come from the base form


class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm

    # Columns shown on the users list page
    list_display = ('email', 'first_Name', 'last_Name', 'userName', 'role', 'is_active')
    ordering = ('-date_joined',)
    search_fields = ('email', 'userName', 'first_Name', 'last_Name')
    filter_horizontal = ()
    list_filter = ()

    # Layout of the "Edit user" page
    fieldsets = (
            (None, {'fields': ('password',)}),
            ('Personal info', {'fields': ('email', 'userName', 'first_Name', 'last_Name', 'role')}),
            ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
        )

    # Layout of the "Add user" page
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('userName', 'password1', 'password2'),
        }),
    )


admin.site.register(User, CustomUserAdmin)
admin.site.register(UserProfile)