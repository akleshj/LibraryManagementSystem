
from django.contrib import admin
from .models import Book, Student, Transaction


# Customize Administration Header
admin.site.site_header = "📚 Library Management Administration"
admin.site.site_title = "Library Admin Portal"
admin.site.index_title = "Welcome to Library Management System"


# Book Administration
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'author',
        'isbn',
        'category',
        'total_copies',
        'available_copies'
    )

    search_fields = ('title', 'author', 'isbn', 'category')
    list_filter = ('category',)
    ordering = ('title',)


# Student Administration
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'student_id',
        'name',
        'email',
        'department',
        'phone'
    )

    search_fields = ('student_id', 'name', 'email')
    list_filter = ('department',)
    ordering = ('name',)


# Transaction Administration
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'student',
        'book',
        'issue_date',
        'due_date',
        'return_date',
        'status',
        'display_fine'
    )

    search_fields = (
        'student__name',
        'student__student_id',
        'book__title'
    )

    list_filter = ('status', 'issue_date', 'due_date')

    ordering = ('-issue_date',)

    @admin.display(description='Fine (₹)')
    def display_fine(self, obj):
        return obj.calculate_fine()
