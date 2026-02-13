"""
Views for the API application.
Custom views using Django REST Framework generic views.
"""

from rest_framework import generics, permissions, status, filters
from django_filters import rest_framework as django_filters
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from .models import Book, Author
from .serializers import BookSerializer, AuthorSerializer
from .filters import BookFilter

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def api_root(request):
    return Response({
        'message': 'Advanced API Project',
        'endpoints': {
            'books': request.build_absolute_uri('books/'),
            'books_create': request.build_absolute_uri('books/create/'),
            'books_update': request.build_absolute_uri('books/update/'),
            'books_delete': request.build_absolute_uri('books/delete/'),
        },
        'features': {
            'filtering': 'Available on /api/books/ endpoint',
            'searching': 'Available on /api/books/ endpoint',
            'ordering': 'Available on /api/books/ endpoint'
        },
        'query_parameters': {
            'filtering': 'title, author__name, publication_year, publication_year__gt, publication_year__lt',
            'searching': 'search=term (searches in title and author__name)',
            'ordering': 'ordering=field (-field for descending)'
        }
    })

# 1. ListView - for retrieving all books with filtering, searching, and ordering
class ListView(generics.ListAPIView):
    """
    List all books with advanced query capabilities.
    
    FILTERING:
    - Filter by title: /api/books/?title=Harry
    - Filter by author name: /api/books/?author__name=Tolkien
    - Filter by publication year: /api/books/?publication_year=1997
    - Filter by year greater than: /api/books/?publication_year__gt=2000
    - Filter by year less than: /api/books/?publication_year__lt=2000
    
    SEARCHING:
    - Search across title and author name: /api/books/?search=magic
      (Searches in book title and author name)
    
    ORDERING:
    - Order by title: /api/books/?ordering=title
    - Order by publication year (descending): /api/books/?ordering=-publication_year
    - Order by author name: /api/books/?ordering=author__name
    - Order by multiple fields: /api/books/?ordering=author__name,title
    
    COMBINED QUERIES:
    - Filter, search, and order together:
      /api/books/?author__name=Tolkien&search=hobbit&ordering=-publication_year
    """
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.AllowAny]
    
    # Set up filtering, searching, and ordering backends
    filter_backends = [
        django_filters.DjangoFilterBackend,  # For filtering
        filters.SearchFilter,                # For searching
        filters.OrderingFilter,              # For ordering
    ]
    
    # Configure filtering
    filterset_class = BookFilter
    
    # Configure search fields (search across title and author name)
    search_fields = ['title', 'author__name']
    
    # Configure ordering fields
    ordering_fields = ['title', 'publication_year', 'author__name', 'id']
    ordering = ['title']  # Default ordering

# 2. DetailView - for retrieving a single book by ID
class DetailView(generics.RetrieveAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.AllowAny]

# 3. CreateView - for adding a new book
class CreateView(generics.CreateAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(
            {'message': 'Book created', 'book': serializer.data},
            status=status.HTTP_201_CREATED
        )

# 4. UpdateView - for modifying an existing book (book ID in request data)
class UpdateView(generics.UpdateAPIView):
    """
    UpdateView for /books/update/ - expects book ID in request data
    Example: PUT /api/books/update/ with {"id": 1, "title": "Updated Title"}
    """
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        # Get book ID from request data (not from URL)
        book_id = self.request.data.get('id')
        if not book_id:
            raise ValidationError({'id': 'Book ID is required in request data'})
        
        try:
            book_id = int(book_id)
        except (ValueError, TypeError):
            raise ValidationError({'id': 'Book ID must be a number'})
        
        return get_object_or_404(Book, id=book_id)
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        return Response(
            {
                'message': 'Book updated successfully',
                'book': serializer.data
            },
            status=status.HTTP_200_OK
        )

# 5. DeleteView - for removing a book (book ID in request data)
class DeleteView(generics.DestroyAPIView):
    """
    DeleteView for /books/delete/ - expects book ID in request data
    Example: DELETE /api/books/delete/ with {"id": 1}
    """
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        # Get book ID from request data (not from URL)
        book_id = self.request.data.get('id')
        if not book_id:
            raise ValidationError({'id': 'Book ID is required in request data'})
        
        try:
            book_id = int(book_id)
        except (ValueError, TypeError):
            raise ValidationError({'id': 'Book ID must be a number'})
        
        return get_object_or_404(Book, id=book_id)
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        book_title = instance.title
        self.perform_destroy(instance)
        
        return Response(
            {
                'message': f'Book "{book_title}" deleted successfully'
            },
            status=status.HTTP_204_NO_CONTENT
        )

# Author views
class AuthorListCreate(generics.ListCreateAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    
    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

class AuthorDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    
    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]
