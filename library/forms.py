
from django import forms
from django.contrib.auth.models import User, Permission
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q

from .models import Book, Student, Transaction


# BOOK FORM
class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = [
            'title', 'author', 'isbn',
            'category', 'total_copies'
        ]

        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'author': forms.TextInput(attrs={'class': 'form-control'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.TextInput(attrs={'class': 'form-control'}),
            'total_copies': forms.NumberInput(attrs={'class': 'form-control'}),
        }


# STUDENT FORM
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'student_id', 'name', 'email',
            'department', 'phone'
        ]

        widgets = {
            'student_id': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
        }


# TRANSACTION FORM
class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['student', 'book', 'due_date']

        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'book': forms.Select(attrs={'class': 'form-select'}),
            'due_date': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'}
            ),
        }

    def clean(self):
        cleaned_data = super().clean()
        book = cleaned_data.get('book')

        if book and book.available_copies <= 0:
            self.add_error('book', 'This book is currently unavailable.')

        return cleaned_data


# LIBRARY PERMISSIONS
def library_permissions():
    return Permission.objects.filter(
        Q(codename__startswith='add_') |
        Q(codename__startswith='change_') |
        Q(codename__startswith='view_'),
        content_type__app_label='library'
    ).order_by('content_type__model', 'codename')


# STAFF CREATION FORM
class StaffCreationForm(UserCreationForm):

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    first_name = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    last_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    permissions = forms.ModelMultipleChoiceField(
        queryset=library_permissions(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Staff Permissions'
    )

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'password1',
            'password2',
            'permissions'
        ]

        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in ['password1', 'password2']:
            self.fields[field].widget.attrs.update({
                'class': 'form-control'
            })

    def save(self, commit=True):
        user = super().save(commit=False)

        user.is_staff = True
        user.is_superuser = False

        if commit:
            user.save()
            self.save_m2m()
            user.user_permissions.set(
                self.cleaned_data['permissions']
            )

        return user


# STAFF EDIT FORM
class StaffEditForm(forms.ModelForm):

    user_permissions = forms.ModelMultipleChoiceField(
        queryset=library_permissions(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Staff Permissions'
    )

    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email',
            'is_active',
            'user_permissions'
        ]

        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(),
        }
