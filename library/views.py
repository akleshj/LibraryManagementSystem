
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import (
    login_required,
    user_passes_test,
    permission_required
)
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction
from django.utils import timezone

from .models import Book, Student, Transaction
from .forms import (
    BookForm,
    StudentForm,
    TransactionForm,
    StaffCreationForm,
    StaffEditForm
)


# -------------------------
# ACCESS CONTROL
# -------------------------

def is_superuser(user):
    return user.is_authenticated and user.is_superuser


# -------------------------
# DASHBOARD
# -------------------------

@login_required(login_url='admin_login')
@user_passes_test(lambda user: user.is_staff, login_url='admin_login')
def dashboard(request):

    context = {
        'total_books': (
            Book.objects.count()
            if request.user.has_perm('library.view_book') else None
        ),

        'total_students': (
            Student.objects.count()
            if request.user.has_perm('library.view_student') else None
        ),

        'issued_books': (
            Transaction.objects.filter(status='Issued').count()
            if request.user.has_perm('library.view_transaction') else None
        ),

        'returned_books': (
            Transaction.objects.filter(status='Returned').count()
            if request.user.has_perm('library.view_transaction') else None
        ),

        'can_view_books': request.user.has_perm('library.view_book'),
        'can_add_books': request.user.has_perm('library.add_book'),

        'can_view_students': request.user.has_perm('library.view_student'),
        'can_add_students': request.user.has_perm('library.add_student'),

        'can_view_transactions': request.user.has_perm(
            'library.view_transaction'
        ),
        'can_issue_books': request.user.has_perm(
            'library.add_transaction'
        ),
        'can_return_books': request.user.has_perm(
            'library.change_transaction'
        ),

        'is_superuser': request.user.is_superuser,
    }

    return render(request, 'library/dashboard.html', context)


# -------------------------
# BOOKS
# -------------------------

@login_required(login_url='admin_login')
@user_passes_test(lambda user: user.is_staff, login_url='admin_login')
@permission_required('library.view_book', login_url='dashboard')
def book_list(request):

    books = Book.objects.all().order_by('title')

    return render(request, 'library/books.html', {
        'books': books
    })


@login_required(login_url='admin_login')
@user_passes_test(lambda user: user.is_staff, login_url='admin_login')
@permission_required('library.add_book', login_url='dashboard')
def add_book(request):

    if request.method == 'POST':
        form = BookForm(request.POST)

        if form.is_valid():
            book = form.save(commit=False)
            book.available_copies = book.total_copies
            book.save()

            messages.success(request, 'Book added successfully!')
            return redirect('books')

    else:
        form = BookForm()

    return render(request, 'library/add_book.html', {
        'form': form
    })


# -------------------------
# ADMIN LOGIN / LOGOUT
# -------------------------

def admin_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('dashboard')

        return render(request, 'library/admin_login.html', {
            'error': 'Invalid username or password, or unauthorized access.'
        })

    return render(request, 'library/admin_login.html')


def admin_logout(request):

    logout(request)

    return redirect('admin_login')


# -------------------------
# STUDENTS
# -------------------------

@login_required(login_url='admin_login')
@user_passes_test(lambda user: user.is_staff, login_url='admin_login')
@permission_required('library.view_student', login_url='dashboard')
def student_list(request):

    students = Student.objects.all().order_by('name')

    return render(request, 'library/students.html', {
        'students': students
    })


@login_required(login_url='admin_login')
@user_passes_test(lambda user: user.is_staff, login_url='admin_login')
@permission_required('library.add_student', login_url='dashboard')
def add_student(request):

    if request.method == 'POST':
        form = StudentForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(request, 'Student added successfully!')
            return redirect('students')

    else:
        form = StudentForm()

    return render(request, 'library/add_student.html', {
        'form': form
    })


# -------------------------
# TRANSACTIONS
# -------------------------

@login_required(login_url='admin_login')
@user_passes_test(lambda user: user.is_staff, login_url='admin_login')
@permission_required('library.view_transaction', login_url='dashboard')
def transaction_list(request):

    transactions = Transaction.objects.all().order_by('-issue_date')

    return render(request, 'library/transactions.html', {
        'transactions': transactions
    })


@login_required(login_url='admin_login')
@user_passes_test(lambda user: user.is_staff, login_url='admin_login')
@permission_required(
    (
        'library.view_transaction',
        'library.add_transaction',
        'library.view_book',
        'library.view_student'
    ),
    login_url='dashboard'
)
def issue_book(request):

    if request.method == 'POST':

        form = TransactionForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                new_transaction = form.save(commit=False)

                book = Book.objects.select_for_update().get(
                    pk=new_transaction.book_id
                )

                if book.available_copies > 0:

                    book.available_copies -= 1
                    book.save()

                    new_transaction.book = book
                    new_transaction.status = 'Issued'
                    new_transaction.save()

                    messages.success(
                        request,
                        'Book issued successfully!'
                    )

                    return redirect('transactions')

                form.add_error(
                    'book',
                    'This book is currently unavailable.'
                )

    else:
        form = TransactionForm()

    return render(request, 'library/issue_book.html', {
        'form': form
    })


@login_required(login_url='admin_login')
@user_passes_test(lambda user: user.is_staff, login_url='admin_login')
@permission_required(
    (
        'library.view_transaction',
        'library.change_transaction'
    ),
    login_url='dashboard'
)
def return_book(request, transaction_id):

    if request.method == 'POST':

        with transaction.atomic():

            book_transaction = get_object_or_404(
                Transaction.objects.select_for_update(),
                id=transaction_id
            )

            if book_transaction.status == 'Issued':

                book = Book.objects.select_for_update().get(
                    id=book_transaction.book_id
                )

                book.available_copies += 1
                book.save()

                book_transaction.status = 'Returned'
                book_transaction.return_date = timezone.localdate()
                book_transaction.save()

                messages.success(
                    request,
                    'Book returned successfully!'
                )

    return redirect('transactions')


# -------------------------
# STAFF MANAGEMENT
# SUPERUSER ONLY
# -------------------------

@login_required(login_url='admin_login')
@user_passes_test(is_superuser, login_url='dashboard')
def staff_list(request):

    staff_members = User.objects.filter(
        is_staff=True,
        is_superuser=False
    ).order_by('username')

    return render(request, 'library/staff_list.html', {
        'staff_members': staff_members
    })


@login_required(login_url='admin_login')
@user_passes_test(is_superuser, login_url='dashboard')
def add_staff(request):

    if request.method == 'POST':

        form = StaffCreationForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Staff account created successfully!'
            )

            return redirect('staff_list')

    else:
        form = StaffCreationForm()

    return render(request, 'library/add_staff.html', {
        'form': form
    })


@login_required(login_url='admin_login')
@user_passes_test(is_superuser, login_url='dashboard')
def edit_staff(request, user_id):

    staff_member = get_object_or_404(
        User,
        id=user_id,
        is_staff=True,
        is_superuser=False
    )

    if request.method == 'POST':

        form = StaffEditForm(
            request.POST,
            instance=staff_member
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Staff details updated successfully!'
            )

            return redirect('staff_list')

    else:
        form = StaffEditForm(instance=staff_member)

    return render(request, 'library/edit_staff.html', {
        'form': form,
        'staff_member': staff_member
    })


@login_required(login_url='admin_login')
@user_passes_test(is_superuser, login_url='dashboard')
def toggle_staff_status(request, user_id):

    if request.method == 'POST':

        staff_member = get_object_or_404(
            User,
            id=user_id,
            is_staff=True,
            is_superuser=False
        )

        staff_member.is_active = not staff_member.is_active

        staff_member.save(update_fields=['is_active'])

        messages.success(
            request,
            'Staff account status updated successfully!'
        )

    return redirect('staff_list')
