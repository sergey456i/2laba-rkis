from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from .models import Author, Book

class BookAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        self.author = Author.objects.create(name="Фёдор Достоевский")
        self.book_data = {
            "title": "Преступление и наказание",
            "author": self.author.id,
            "year": 1866,
            "genre": "Психологический роман",
            "category": "fiction",  # ← точно из CATEGORY_CHOICES
            "publisher": "Русский вестник"
            # cover и file НЕ передаём — они допускают blank=True
        }

    def test_create_book_as_admin(self):
        """Админ может создать книгу — возвращается 201"""
        self.client.force_authenticate(user=self.admin)
        response = self.client.post('/api/books/', self.book_data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Book.objects.count(), 1)
        self.assertEqual(Book.objects.first().title, "Преступление и наказание")

    def test_create_duplicate_book(self):
        """Нельзя создать дубликат книги (уникальность по title+author+year+publisher)"""
        self.client.force_authenticate(user=self.admin)
        # Первое создание
        response1 = self.client.post('/api/books/', self.book_data, format='json')
        self.assertEqual(response1.status_code, 201)

        # Попытка дублирования
        response2 = self.client.post('/api/books/', self.book_data, format='json')
        self.assertEqual(response2.status_code, 400)
        self.assertIn('non_field_errors', response2.data)
        self.assertEqual(Book.objects.count(), 1)

    def test_list_books_unauthenticated(self):
        """Любой пользователь может получить список книг"""
        # Создаём книгу от имени админа
        self.client.force_authenticate(user=self.admin)
        self.client.post('/api/books/', self.book_data, format='json')
        self.client.force_authenticate(user=None)  # анонимный пользователь

        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], "Преступление и наказание")