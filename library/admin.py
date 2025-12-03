from django.contrib import admin
from .models import Author, Book

@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'year', 'category', 'publisher']
    list_filter = ['category', 'genre', 'year']
    search_fields = ['title', 'author__name']
    readonly_fields = ['id']