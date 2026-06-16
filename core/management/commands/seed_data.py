from django.core.management.base import BaseCommand
from core.models import User, Category, Book

class Command(BaseCommand):
    help = 'Seeds the database with default categories, books, and user accounts'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        # 1. Create Librarian (Superuser)
        librarian_username = 'librarian'
        if not User.objects.filter(username=librarian_username).exists():
            User.objects.create_superuser(
                username=librarian_username,
                email='librarian@athena.edu',
                password='password123',
                role='librarian',
                member_id='LIB001',
                first_name='Sarah',
                last_name='Conner'
            )
            self.stdout.write(self.style.SUCCESS(f'Created Librarian account: username={librarian_username}, password=password123'))
        else:
            self.stdout.write('Librarian account already exists.')

        # 2. Create Student
        student_username = 'student'
        if not User.objects.filter(username=student_username).exists():
            User.objects.create_user(
                username=student_username,
                email='student@athena.edu',
                password='password123',
                role='student',
                member_id='STU001',
                first_name='John',
                last_name='Doe'
            )
            self.stdout.write(self.style.SUCCESS(f'Created Student account: username={student_username}, password=password123'))
        else:
            self.stdout.write('Student account already exists.')

        # 3. Create Categories
        categories_data = [
            {'name': 'Computer Science & IT', 'description': 'Software development, programming, algorithms, networks, and databases.'},
            {'name': 'Science & Mathematics', 'description': 'Physics, chemistry, biology, calculus, linear algebra, and statistics.'},
            {'name': 'Literature & Fiction', 'description': 'Classical literature, historical fiction, sci-fi, and prose.'},
            {'name': 'Business & Economics', 'description': 'Finance, accounting, marketing, microeconomics, and leadership.'},
        ]
        
        categories = {}
        for cat_info in categories_data:
            cat, created = Category.objects.get_or_create(name=cat_info['name'], defaults={'description': cat_info['description']})
            categories[cat.name] = cat
            if created:
                self.stdout.write(f"Category '{cat.name}' created.")

        # 4. Create Books
        books_data = [
            {
                'title': 'Introduction to Algorithms',
                'author': 'Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein',
                'isbn': '9780262033848',
                'category': categories['Computer Science & IT'],
                'total_copies': 5,
                'location': 'Shelf C-1',
                'description': 'A comprehensive guide to the design and analysis of computer algorithms.'
            },
            {
                'title': 'Design Patterns: Elements of Reusable Object-Oriented Software',
                'author': 'Erich Gamma, Richard Helm, Ralph Johnson, John Vlissides',
                'isbn': '9780201633610',
                'category': categories['Computer Science & IT'],
                'total_copies': 3,
                'location': 'Shelf C-2',
                'description': 'A classic book on architectural design patterns in software development.'
            },
            {
                'title': 'Clean Code: A Handbook of Agile Software Craftsmanship',
                'author': 'Robert C. Martin',
                'isbn': '9780132350884',
                'category': categories['Computer Science & IT'],
                'total_copies': 4,
                'location': 'Shelf C-3',
                'description': 'A handbook on writing readable, clean, and maintainable software.'
            },
            {
                'title': 'A Brief History of Time',
                'author': 'Stephen Hawking',
                'isbn': '9780553380163',
                'category': categories['Science & Mathematics'],
                'total_copies': 2,
                'location': 'Shelf S-1',
                'description': "Stephen Hawking's landmark introduction to the origin and fate of the universe."
            },
            {
                'title': 'Calculus',
                'author': 'Michael Spivak',
                'isbn': '9780914098911',
                'category': categories['Science & Mathematics'],
                'total_copies': 3,
                'location': 'Shelf S-2',
                'description': 'A rigorous and intuitive introduction to single variable calculus concepts.'
            },
            {
                'title': 'To Kill a Mockingbird',
                'author': 'Harper Lee',
                'isbn': '9780446310789',
                'category': categories['Literature & Fiction'],
                'total_copies': 5,
                'location': 'Shelf L-1',
                'description': 'The classic American novel exploring racism and legal justice.'
            },
            {
                'title': '1984',
                'author': 'George Orwell',
                'isbn': '9780451524935',
                'category': categories['Literature & Fiction'],
                'total_copies': 4,
                'location': 'Shelf L-2',
                'description': 'A dystopian social science fiction novel focusing on state control and surveillance.'
            },
            {
                'title': 'The Lean Startup',
                'author': 'Eric Ries',
                'isbn': '9780307887894',
                'category': categories['Business & Economics'],
                'total_copies': 3,
                'location': 'Shelf B-1',
                'description': 'How constant innovation creates radically successful businesses.'
            }
        ]

        for book_info in books_data:
            book, created = Book.objects.get_or_create(
                isbn=book_info['isbn'],
                defaults={
                    'title': book_info['title'],
                    'author': book_info['author'],
                    'category': book_info['category'],
                    'total_copies': book_info['total_copies'],
                    'location': book_info['location'],
                    'description': book_info['description']
                }
            )
            if created:
                self.stdout.write(f"Book '{book.title}' created.")

        self.stdout.write(self.style.SUCCESS('Database seeding completed successfully!'))
