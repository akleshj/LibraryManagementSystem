
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    # Books
    path('books/', views.book_list, name='books'),
    path('books/add/', views.add_book, name='add_book'),

    # Admin Authentication
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-logout/', views.admin_logout, name='admin_logout'),

    # Students
    path('students/', views.student_list, name='students'),
    path('students/add/', views.add_student, name='add_student'),

    # Transactions
    path('transactions/', views.transaction_list, name='transactions'),
    path('transactions/issue/', views.issue_book, name='issue_book'),
    path(
        'transactions/return/<int:transaction_id>/',
        views.return_book,
        name='return_book'
    ),

    # Staff Management
    path('staff/', views.staff_list, name='staff_list'),
    path('staff/add/', views.add_staff, name='add_staff'),
    path('staff/edit/<int:user_id>/', views.edit_staff, name='edit_staff'),
    path(
        'staff/toggle-status/<int:user_id>/',
        views.toggle_staff_status,
        name='toggle_staff_status'
    ),
]
