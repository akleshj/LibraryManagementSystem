
from django.db import models


# 1. Book Model
class Book(models.Model):

    title = models.CharField(max_length=200)

    author = models.CharField(max_length=100)

    isbn = models.CharField(max_length=20, unique=True)

    category = models.CharField(max_length=100)

    total_copies = models.PositiveIntegerField(default=1)

    available_copies = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.title


# 2. Student Model
class Student(models.Model):

    student_id = models.CharField(
        max_length=20,
        unique=True
    )

    name = models.CharField(max_length=100)

    email = models.EmailField(unique=True)

    department = models.CharField(max_length=100)

    phone = models.CharField(max_length=15)

    def __str__(self):
        return self.name


# 3. Transaction Model

class Transaction(models.Model):
    STATUS_CHOICES = [
        ('Issued', 'Issued'),
        ('Returned', 'Returned')
    ]

    FINE_PER_DAY = 5

    book = models.ForeignKey(Book, on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Issued'
    )

    def calculate_fine(self):
        from django.utils import timezone

        end_date = self.return_date or timezone.localdate()

        if end_date > self.due_date:
            overdue_days = (end_date - self.due_date).days
            return overdue_days * self.FINE_PER_DAY

        return 0

    def __str__(self):
        return f"{self.student.name} - {self.book.title}"
