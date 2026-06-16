from django.urls import path
from . import views

urlpatterns = [
    # Catalog
    path('', views.BookCatalogView.as_view(), name='catalog'),
    path('book/<int:pk>/', views.BookDetailView.as_view(), name='book_detail'),
    
    # Auth
    path('register/', views.UserRegisterView.as_view(), name='register'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.UserLogoutView.as_view(), name='logout'),
    
    # Dashboards
    path('dashboard/', views.DashboardView.as_view(), name='dashboard'),
    path('dashboard/student/', views.StudentDashboardView.as_view(), name='student_dashboard'),
    path('dashboard/librarian/', views.LibrarianDashboardView.as_view(), name='librarian_dashboard'),
    
    # Librarian Book & Category CRUD
    path('book/add/', views.BookCreateView.as_view(), name='book_add'),
    path('book/<int:pk>/edit/', views.BookUpdateView.as_view(), name='book_edit'),
    path('book/<int:pk>/delete/', views.BookDeleteView.as_view(), name='book_delete'),
    path('category/add/', views.CategoryCreateView.as_view(), name='category_add'),
    
    # Borrow & Return Workflow
    path('book/<int:pk>/request-borrow/', views.RequestBorrowView.as_view(), name='request_borrow'),
    path('borrow/<int:pk>/approve/', views.ApproveBorrowView.as_view(), name='approve_borrow'),
    path('borrow/<int:pk>/reject/', views.RejectBorrowView.as_view(), name='reject_borrow'),
    path('borrow/<int:pk>/return/', views.ReturnBookView.as_view(), name='return_book'),
    
    # Fine Workflow
    path('fine/<int:pk>/pay/', views.PayFineView.as_view(), name='pay_fine'),
]
