from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.utils.decorators import method_decorator
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.urls import reverse_lazy
from django.db.models import Q, Count, Sum
from datetime import date, timedelta
from .models import User, Book, Category, BorrowRecord, Fine
from .forms import UserRegistrationForm, BookForm, CategoryForm
from django.contrib.auth.forms import AuthenticationForm

# Helper decorator for views
def librarian_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_librarian:
            messages.error(request, "Access denied. Librarian privileges required.")
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

class LibrarianRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_librarian
    
    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return redirect('login')
        messages.error(self.request, "Access denied. Librarian privileges required.")
        return redirect('dashboard')


# Authentication Views
class UserRegisterView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = UserRegistrationForm()
        return render(request, 'core/register.html', {'form': form})

    def post(self, request):
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Account created successfully for {user.username}! You are now logged in.")
            login(request, user)
            return redirect('dashboard')
        return render(request, 'core/register.html', {'form': form})


class UserLoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard')
        form = AuthenticationForm()
        return render(request, 'core/login.html', {'form': form})

    def post(self, request):
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('dashboard')
        messages.error(request, "Invalid username or password.")
        return render(request, 'core/login.html', {'form': form})


class UserLogoutView(View):
    def get(self, request):
        logout(request)
        messages.info(request, "You have been logged out.")
        return redirect('login')


# Dashboard Dispatcher
class DashboardView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.is_librarian:
            return redirect('librarian_dashboard')
        return redirect('student_dashboard')


# Librarian Dashboard
class LibrarianDashboardView(LibrarianRequiredMixin, View):
    def get(self, request):
        # Calculate stats
        total_books = Book.objects.aggregate(total=Sum('total_copies'))['total'] or 0
        total_unique_books = Book.objects.count()
        total_members = User.objects.filter(role='student').count()
        active_borrows = BorrowRecord.objects.filter(status='issued').count()
        pending_requests = BorrowRecord.objects.filter(status='requested').count()
        
        # Calculate overdue books (status='issued' and due_date < today)
        overdue_books_count = BorrowRecord.objects.filter(status='issued', due_date__lt=date.today()).count()
        
        # Fines collected and outstanding
        total_fines_collected = Fine.objects.filter(status='paid').aggregate(total=Sum('amount'))['total'] or 0.00
        total_fines_outstanding = Fine.objects.filter(status='unpaid').aggregate(total=Sum('amount'))['total'] or 0.00
        
        # Pending borrowing requests list
        pending_borrows = BorrowRecord.objects.filter(status='requested').select_related('user', 'book').order_name('-id') if hasattr(BorrowRecord.objects, 'order_name') else BorrowRecord.objects.filter(status='requested').select_related('user', 'book').order_by('-id')
        
        # Active borrows list
        current_borrows = BorrowRecord.objects.filter(status='issued').select_related('user', 'book').order_by('due_date')
        
        # Recent returns
        recent_returns = BorrowRecord.objects.filter(status='returned').select_related('user', 'book').order_by('-return_date')[:5]

        # Outstanding unpaid fines list
        unpaid_fines_list = Fine.objects.filter(status='unpaid').select_related('borrow_record__user', 'borrow_record__book').order_by('-id')

        # Charts data: Borrows by category
        categories = Category.objects.annotate(borrow_count=Count('books__borrows')).filter(borrow_count__gt=0)
        chart_labels = [c.name for c in categories]
        chart_data = [c.borrow_count for c in categories]

        context = {
            'total_books': total_books,
            'total_unique_books': total_unique_books,
            'total_members': total_members,
            'active_borrows': active_borrows,
            'pending_requests': pending_requests,
            'overdue_books_count': overdue_books_count,
            'total_fines_collected': total_fines_collected,
            'total_fines_outstanding': total_fines_outstanding,
            'pending_borrows': pending_borrows,
            'current_borrows': current_borrows,
            'recent_returns': recent_returns,
            'unpaid_fines': unpaid_fines_list,
            'chart_labels': chart_labels,
            'chart_data': chart_data,
        }
        return render(request, 'core/dashboard_librarian.html', context)


# Student Dashboard
class StudentDashboardView(LoginRequiredMixin, View):
    def get(self, request):
        user = request.user
        if user.is_librarian:
            return redirect('librarian_dashboard')
            
        # Stats
        my_requests = BorrowRecord.objects.filter(user=user, status='requested').select_related('book').order_by('-id')
        my_active_borrows = BorrowRecord.objects.filter(user=user, status='issued').select_related('book').order_by('due_date')
        my_history = BorrowRecord.objects.filter(user=user, status__in=['returned', 'rejected']).select_related('book').order_by('-id')
        
        # Outstanding fines
        my_fines = Fine.objects.filter(borrow_record__user=user, status='unpaid').select_related('borrow_record__book')
        total_fine_amount = my_fines.aggregate(total=Sum('amount'))['total'] or 0.00

        # Process real-time fine estimation for active borrows
        active_loans_with_estimates = []
        for record in my_active_borrows:
            estimated_fine = record.calculate_fine()
            active_loans_with_estimates.append({
                'record': record,
                'estimated_fine': estimated_fine
            })
        
        context = {
            'my_requests': my_requests,
            'my_active_borrows': active_loans_with_estimates,
            'my_history': my_history,
            'my_fines': my_fines,
            'total_fine_amount': total_fine_amount,
        }
        return render(request, 'core/dashboard_student.html', context)


# Book Catalog View
class BookCatalogView(ListView):
    model = Book
    template_name = 'core/catalog.html'
    context_object_name = 'books'
    paginate_by = 12

    def get_queryset(self):
        queryset = Book.objects.all().select_related('category')
        
        # Searching
        q = self.request.GET.get('q', '')
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q) |
                Q(author__icontains=q) |
                Q(isbn__icontains=q)
            )
            
        # Category filtering
        cat_slug = self.request.GET.get('category', '')
        if cat_slug:
            queryset = queryset.filter(category__slug=cat_slug)
            
        # Availability filter
        avail = self.request.GET.get('available', '')
        if avail == 'true':
            queryset = queryset.filter(available_copies__gt=0)
            
        return queryset.order_by('title')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['selected_category'] = self.request.GET.get('category', '')
        context['search_query'] = self.request.GET.get('q', '')
        context['only_available'] = self.request.GET.get('available', '') == 'true'
        return context


# Book Detail View
class BookDetailView(DetailView):
    model = Book
    template_name = 'core/book_detail.html'
    context_object_name = 'book'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            # Check if student already requested or borrowed this book
            context['active_borrow'] = BorrowRecord.objects.filter(
                user=self.request.user, 
                book=self.object, 
                status__in=['requested', 'issued']
            ).first()
        return context


# Borrow Book Workflow: Student Request
class RequestBorrowView(LoginRequiredMixin, View):
    def post(self, request, pk):
        if request.user.is_librarian:
            messages.error(request, "Librarians cannot request to borrow books.")
            return redirect('book_detail', pk=pk)
            
        book = get_object_or_404(Book, pk=pk)
        
        # Rule 1: Book must be available
        if book.available_copies <= 0:
            messages.error(request, "This book is currently out of stock.")
            return redirect('book_detail', pk=pk)
            
        # Rule 2: Limit active requests/issues to 3
        active_count = BorrowRecord.objects.filter(
            user=request.user, 
            status__in=['requested', 'issued']
        ).count()
        if active_count >= 3:
            messages.error(request, "You have reached the maximum limit of 3 active borrows/requests.")
            return redirect('book_detail', pk=pk)
            
        # Rule 3: No unpaid fines
        unpaid_fines = Fine.objects.filter(borrow_record__user=request.user, status='unpaid').exists()
        if unpaid_fines:
            messages.error(request, "You have unpaid fines. Please clear them before borrowing new books.")
            return redirect('dashboard')
            
        # Rule 4: No duplicate active requests for same book
        duplicate = BorrowRecord.objects.filter(
            user=request.user,
            book=book,
            status__in=['requested', 'issued']
        ).exists()
        if duplicate:
            messages.error(request, "You already have an active request or loan for this book.")
            return redirect('book_detail', pk=pk)

        # Create record
        BorrowRecord.objects.create(
            user=request.user,
            book=book,
            status='requested'
        )
        messages.success(request, f"Borrow request for '{book.title}' submitted successfully.")
        return redirect('dashboard')


# Borrow Book Workflow: Librarian Approve
class ApproveBorrowView(LibrarianRequiredMixin, View):
    def post(self, request, pk):
        record = get_object_or_404(BorrowRecord, pk=pk)
        if record.status != 'requested':
            messages.error(request, "This request cannot be approved in its current state.")
            return redirect('dashboard')
            
        book = record.book
        if book.available_copies <= 0:
            messages.error(request, f"Cannot approve. '{book.title}' has no copies available.")
            return redirect('dashboard')
            
        # Update record and book inventory
        record.status = 'issued'
        record.due_date = date.today() + timedelta(days=14) # 14 day borrowing limit
        record.save()
        
        book.available_copies -= 1
        book.save()
        
        messages.success(request, f"Approved borrow request for {record.user.username} - '{book.title}'. Due date: {record.due_date}.")
        return redirect('dashboard')


# Borrow Book Workflow: Librarian Reject
class RejectBorrowView(LibrarianRequiredMixin, View):
    def post(self, request, pk):
        record = get_object_or_404(BorrowRecord, pk=pk)
        if record.status != 'requested':
            messages.error(request, "This request cannot be rejected.")
            return redirect('dashboard')
            
        record.status = 'rejected'
        record.save()
        
        messages.warning(request, f"Rejected borrow request for {record.user.username} - '{record.book.title}'.")
        return redirect('dashboard')


# Borrow Book Workflow: Librarian Return & Fine Calculation
class ReturnBookView(LibrarianRequiredMixin, View):
    def post(self, request, pk):
        record = get_object_or_404(BorrowRecord, pk=pk)
        if record.status != 'issued':
            messages.error(request, "This book has not been issued or is already returned.")
            return redirect('dashboard')
            
        # Update record
        record.status = 'returned'
        record.return_date = date.today()
        record.save()
        
        # Return to stock
        book = record.book
        book.available_copies += 1
        book.save()
        
        # Calculate fine
        fine_amt = record.calculate_fine()
        if fine_amt > 0:
            # Create a Fine entry
            Fine.objects.create(
                borrow_record=record,
                amount=fine_amt,
                status='unpaid'
            )
            messages.warning(request, f"Book returned. Overdue fine of ₹{fine_amt} applied for {record.user.username}.")
        else:
            messages.success(request, f"Book returned successfully on time by {record.user.username}.")
            
        return redirect('dashboard')


# Fine Management: Librarian Mark Paid
class PayFineView(LibrarianRequiredMixin, View):
    def post(self, request, pk):
        fine = get_object_or_404(Fine, pk=pk)
        if fine.status == 'paid':
            messages.info(request, "This fine has already been paid.")
        else:
            fine.status = 'paid'
            fine.save()
            messages.success(request, f"Fine of ₹{fine.amount} for {fine.borrow_record.user.username} marked as PAID.")
        return redirect('dashboard')


# Librarian CRUD for Books and Categories
class BookCreateView(LibrarianRequiredMixin, CreateView):
    model = Book
    form_class = BookForm
    template_name = 'core/book_form.html'
    success_url = reverse_lazy('catalog')

    def form_valid(self, form):
        messages.success(self.request, "Book added to catalog successfully.")
        return super().form_valid(form)


class BookUpdateView(LibrarianRequiredMixin, UpdateView):
    model = Book
    form_class = BookForm
    template_name = 'core/book_form.html'
    success_url = reverse_lazy('catalog')

    def form_valid(self, form):
        # Re-evaluate available copies if total copies changed
        book = form.save(commit=False)
        old_book = Book.objects.get(pk=book.pk)
        diff = book.total_copies - old_book.total_copies
        if diff != 0:
            book.available_copies += diff
        book.save()
        messages.success(self.request, f"'{book.title}' updated successfully.")
        return redirect('book_detail', pk=book.pk)


class BookDeleteView(LibrarianRequiredMixin, DeleteView):
    model = Book
    template_name = 'core/book_confirm_delete.html'
    success_url = reverse_lazy('catalog')

    def delete(self, request, *args, **kwargs):
        book = self.get_object()
        # Verify if book has active borrows
        if BorrowRecord.objects.filter(book=book, status='issued').exists():
            messages.error(request, f"Cannot delete '{book.title}' because it has active borrowings.")
            return redirect('book_detail', pk=book.pk)
        messages.warning(request, f"Book '{book.title}' deleted from catalog.")
        return super().delete(request, *args, **kwargs)


class CategoryCreateView(LibrarianRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = 'core/category_form.html'
    success_url = reverse_lazy('catalog')

    def form_valid(self, form):
        messages.success(self.request, "New category created successfully.")
        return super().form_valid(form)
