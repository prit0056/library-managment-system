from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.text import slugify
from datetime import date, timedelta

class User(AbstractUser):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('librarian', 'Librarian'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=15, blank=True)
    member_id = models.CharField(max_length=20, unique=True, blank=True, null=True)

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_librarian(self):
        return self.role == 'librarian'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    isbn = models.CharField(max_length=13, unique=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='books')
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True)
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)
    location = models.CharField(max_length=100, blank=True, help_text="e.g. Shelf A-3")

    def save(self, *args, **kwargs):
        if self._state.adding:
            # For new books, available copies equal total copies
            self.available_copies = self.total_copies
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class BorrowRecord(models.Model):
    STATUS_CHOICES = (
        ('requested', 'Requested'),
        ('issued', 'Issued'),
        ('returned', 'Returned'),
        ('rejected', 'Rejected'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrows')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrows')
    borrow_date = models.DateField(auto_now_add=True)
    due_date = models.DateField(null=True, blank=True)
    return_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='requested')

    def calculate_fine(self):
        fine_rate = 10 # Fine per day (e.g. ₹10 or $10)
        if self.status == 'issued':
            today = date.today()
            if self.due_date and today > self.due_date:
                return (today - self.due_date).days * fine_rate
        elif self.status == 'returned' and self.return_date and self.due_date:
            if self.return_date > self.due_date:
                return (self.return_date - self.due_date).days * fine_rate
        return 0

    @property
    def fine_amount(self):
        if hasattr(self, 'fine'):
            return self.fine.amount
        return self.calculate_fine()

    def __str__(self):
        return f"{self.user.username} - {self.book.title} ({self.get_status_display()})"


class Fine(models.Model):
    STATUS_CHOICES = (
        ('unpaid', 'Unpaid'),
        ('paid', 'Paid'),
    )
    borrow_record = models.OneToOneField(BorrowRecord, on_delete=models.CASCADE, related_name='fine')
    amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='unpaid')

    def __str__(self):
        return f"Fine: {self.amount} for {self.borrow_record.user.username} ({self.get_status_display()})"

