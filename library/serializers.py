from rest_framework import serializers
from .models import Author, Book

class AuthorSerializer(serializers.ModelSerializer):
    books = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = Author
        fields = ['id', 'name', 'biography', 'books']

class BookSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.name', read_only=True)

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'author_name', 'year', 'genre',
            'category', 'publisher', 'cover', 'file'
        ]

    def validate_year(self, value):
        if not (1000 <= value <= 9999):
            raise serializers.ValidationError("Год должен быть от 1000 до 9999.")
        return value

    def validate(self, attrs):
        title = attrs.get('title')
        author = attrs.get('author')
        year = attrs.get('year')
        publisher = attrs.get('publisher')
        category = attrs.get('category')

        if Book.objects.filter(
            title=title, author=author, year=year, publisher=publisher
        ).exists():
            raise serializers.ValidationError(
                "Книга с таким названием, автором, годом и издательством уже существует."
            )

        # Добавочная логика по категориям:
        # Учебники: уникальность по году и издательству (уже в UniqueConstraint)
        # Художественные: можно разные издательства — тоже проверяется через constraint
        # Дополнительных ограничений не требуется, так как constraint уже обеспечивает нужное поведение.

        return attrs