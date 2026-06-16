from django.test import TestCase
from django.urls import reverse
from datetime import date, timedelta
from .models import User, Category, Book, BorrowRecord, Fine

class LibrarySystemTestCase(TestCase):
    def setUp(self):
        # Create categories
        self.category = Category.objects.create(name="Computer Science", slug="computer-science")
        
        # Create books
        self.book = Book.objects.create(
            title="Introduction to Algorithms",
            author="CLRS",
            isbn="9780262033848",
            category=self.category,
            total_copies=2,
            available_copies=2,
            location="Shelf C-1"
        )
        self.book_out_of_stock = Book.objects.create(
            title="Design Patterns",
            author="Gang of Four",
            isbn="9780201633610",
            category=self.category,
            total_copies=0,
            available_copies=0,
            location="Shelf C-2"
        )

        # Create users
        self.student = User.objects.create_user(
            username="student1",
            password="password123",
            role="student",
            member_id="STU001"
        )
        self.librarian = User.objects.create_user(
            username="librarian1",
            password="password123",
            role="librarian",
            member_id="LIB001"
        )

    def test_custom_user_roles(self):
        self.assertTrue(self.student.is_student)
        self.assertFalse(self.student.is_librarian)
        self.assertTrue(self.librarian.is_librarian)
        self.assertFalse(self.librarian.is_student)

    def test_request_borrow_workflow(self):
        # Login student
        self.client.login(username="student1", password="password123")
        
        # Request book
        response = self.client.post(reverse('request_borrow', args=[self.book.pk]))
        self.assertEqual(response.status_code, 302) # Redirect to dashboard
        
        # Verify BorrowRecord was created
        record = BorrowRecord.objects.filter(user=self.student, book=self.book).first()
        self.assertIsNotNone(record)
        self.assertEqual(record.status, 'requested')
        
        # Book inventory shouldn't decrement yet
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 2)

    def test_request_borrow_validation_out_of_stock(self):
        self.client.login(username="student1", password="password123")
        
        # Request out of stock book
        response = self.client.post(reverse('request_borrow', args=[self.book_out_of_stock.pk]))
        self.assertEqual(response.status_code, 302)
        
        # Verify BorrowRecord was NOT created
        record = BorrowRecord.objects.filter(user=self.student, book=self.book_out_of_stock).first()
        self.assertIsNone(record)

    def test_librarian_approval_workflow(self):
        # Create request first
        record = BorrowRecord.objects.create(
            user=self.student,
            book=self.book,
            status='requested'
        )
        
        # Login as librarian
        self.client.login(username="librarian1", password="password123")
        
        # Approve request
        response = self.client.post(reverse('approve_borrow', args=[record.pk]))
        self.assertEqual(response.status_code, 302)
        
        # Verify status and dates
        record.refresh_from_db()
        self.assertEqual(record.status, 'issued')
        self.assertEqual(record.due_date, date.today() + timedelta(days=14))
        
        # Verify book availability decremented
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 1)

    def test_fine_calculation_on_overdue_return(self):
        # Create an issued record with past due date (3 days overdue)
        past_due = date.today() - timedelta(days=3)
        record = BorrowRecord.objects.create(
            user=self.student,
            book=self.book,
            status='issued',
            due_date=past_due
        )
        self.book.available_copies = 1
        self.book.save()

        # Login as librarian
        self.client.login(username="librarian1", password="password123")

        # Process return
        response = self.client.post(reverse('return_book', args=[record.pk]))
        self.assertEqual(response.status_code, 302)

        record.refresh_from_db()
        self.assertEqual(record.status, 'returned')
        self.assertEqual(record.return_date, date.today())

        # Book availability should increment
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 2)

        # Fine should be created (3 days overdue * ₹10/day = ₹30)
        fine = Fine.objects.filter(borrow_record=record).first()
        self.assertIsNotNone(fine)
        self.assertEqual(fine.amount, 30.00)
        self.assertEqual(fine.status, 'unpaid')

    def test_max_borrow_limit(self):
        # Create 3 active loans for the student
        for i in range(3):
            book = Book.objects.create(
                title=f"Book {i}",
                author="Author",
                isbn=f"111111111111{i}",
                category=self.category,
                total_copies=1,
                available_copies=1
            )
            BorrowRecord.objects.create(
                user=self.student,
                book=book,
                status='issued',
                due_date=date.today() + timedelta(days=14)
            )

        self.client.login(username="student1", password="password123")
        
        # Request 4th book
        response = self.client.post(reverse('request_borrow', args=[self.book.pk]))
        self.assertEqual(response.status_code, 302)

        # Record should NOT be created
        record = BorrowRecord.objects.filter(user=self.student, book=self.book).first()
        self.assertIsNone(record)

