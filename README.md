# Athena LMS — Library Management System

A high-fidelity, production-ready **Library Management System (LMS)** built with Python, Django, SQLite/MySQL, Tailwind CSS, and HTML5.

This project was built as a placement showcase highlighting clean architecture, interactive web dashboards, comprehensive business logic validation, automated test suites, and dynamic charting systems.

---

## Key Features

1. **Role-Based Auth & Access Control**: 
   - **Librarians**: Full inventory control (CRUD for books & categories), approve or reject borrow requests, process returned books, manage outstanding student fines, and monitor system analytics.
   - **Students**: Browse/search the catalog, request borrows, track active borrowings, view outstanding fine statements, and track return dates.
2. **Robust Borrowing Rules Engine**:
   - **Limits**: Students are restricted to a maximum of **3 active borrows** (including pending requests) at any time.
   - **Suspensions**: Borrowing permissions are immediately suspended if a student has unpaid fines.
   - **Return Deadlines**: Standard loan period of **14 days**.
3. **Automated Fine Processing**:
   - Auto-calculates overdue fines at a rate of **₹10 per day** immediately when a librarian processes a late return.
4. **Interactive Dashboard Analytics**:
   - Real-time data counters showing total stock, active loans, pending actions, and overdue lists.
   - Visual charts (powered by Chart.js) displaying distribution of borrowings by book category.
5. **Modern, Responsive Frontend Design**:
   - Custom fluid design leveraging **Tailwind CSS**.
   - sidebar navigation, status badges, glowing focus rings, modal triggers, and dynamic Toast alert systems.

---

## Tech Stack
- **Backend**: Python 3.14+ & Django 5.x
- **Frontend**: HTML5, Vanilla CSS, Tailwind CSS (CDN), FontAwesome Icons, Chart.js
- **Database**: SQLite (local development fallback) or MySQL (production/configured environment)

---

## Installation & Local Setup

### 1. Clone or Extract the Project
Ensure you are in the project root directory: `c:\Users\HP\Desktop\library manegment`.

### 2. Set Up Virtual Environment
Create and activate a python virtual environment:
```powershell
# Create venv
python -m venv venv

# Activate venv (PowerShell)
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
Install packages listed in `requirements.txt`:
```powershell
pip install -r requirements.txt
```
*(Note: We use `pymysql` as the MySQL database driver to avoid build/compiler errors on Windows.)*

### 4. Environment Variables Configuration
A default `.env` file is prepared to run SQLite out of the box. 

To run on a **MySQL Database**:
1. Open `.env` in a text editor.
2. Uncomment the `DATABASE_URL` line for MySQL:
   ```env
   DATABASE_URL=mysql://root:password@localhost:3306/library_db
   ```
3. Update `root`, `password`, `localhost`, and `library_db` to match your MySQL server credentials.
4. Ensure your MySQL server is running and a database named `library_db` (or your chosen name) exists.

### 5. Apply Database Migrations
Create schema tables inside the database:
```powershell
python manage.py migrate
```

### 6. Seed Sample Data & User Accounts
We have provided a custom management command to seed the database with sample categories, books, and pre-configured user credentials. Run:
```powershell
python manage.py seed_data
```

### 7. Run the Local Development Server
Launch the server:
```powershell
python manage.py runserver
```
Navigate to `http://127.0.0.1:8000/` in your browser.

---

## Testing & Verification

### Run Automated Tests
A suite of unit tests validates core workflow constraints (role validation, borrow constraints, fine calculations, out of stock checks).
To execute the tests:
```powershell
python manage.py test core
```

### Default Credentials (for testing)

- **Librarian (Superuser)**:
  - **Username**: `librarian`
  - **Password**: `password123`
- **Student**:
  - **Username**: `student`
  - **Password**: `password123`

---

## Directory Layout
```
├── core/
│   ├── management/commands/seed_data.py   # Seeding command
│   ├── migrations/                        # Database schema migrations
│   ├── forms.py                           # Form elements styled with Tailwind
│   ├── models.py                          # User, Book, BorrowRecord, Fine models
│   ├── tests.py                           # Automated test suites
│   ├── urls.py                            # Routing paths
│   └── views.py                           # Dashboards & transaction views
├── library_system/
│   ├── settings.py                        # Project settings (.env integration)
│   └── urls.py                            # Root routing URLs
├── templates/
│   └── core/
│       ├── base.html                      # Sidebar layout & navigation
│       ├── catalog.html                   # Book search & filter catalog grid
│       ├── book_detail.html               # Book details & borrow buttons
│       ├── dashboard_librarian.html       # Librarian dashboard & analytics chart
│       ├── dashboard_student.html         # Student status dashboard
│       ├── login.html                     # Styled sign-in screen
│       └── register.html                  # Styled registration screen
├── static/                                # Static files folder
├── media/                                 # User uploaded files (covers)
├── requirements.txt                       # Package dependencies
└── .env                                   # Local environment details
```

