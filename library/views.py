
from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from rest_framework.pagination import PageNumberPagination
from rest_framework.exceptions import ValidationError
from drf_spectacular.utils import (
    extend_schema,
    extend_schema_view,
    OpenApiParameter,
)

from library.models import Book
from library.serializers import BookSerializer


class BookPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "pageSize"
    max_page_size = 100


@extend_schema_view(
    list=extend_schema(
        summary="List all books",
        description="Retrieve a paginated list of books with optional filtering and search.",
        parameters=[
            OpenApiParameter(
                name="genre",
                description="Filter books by genre.",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="year",
                description="Filter books by publication year.",
                required=False,
                type=int,
            ),
            OpenApiParameter(
                name="search",
                description="Search books by title or author.",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="page",
                description="Page number.",
                required=False,
                type=int,
            ),
            OpenApiParameter(
                name="pageSize",
                description="Number of books per page (maximum 100).",
                required=False,
                type=int,
            ),
        ],
    ),
    retrieve=extend_schema(
        summary="Retrieve a book",
        description="Retrieve details of a book by its ID.",
    ),
    create=extend_schema(
        summary="Create a book",
        description="Add a new book to the library.",
    ),
    update=extend_schema(
        summary="Update a book",
        description="Replace all fields of an existing book.",
    ),
    partial_update=extend_schema(
        summary="Partially update a book",
        description="Update selected fields of an existing book.",
    ),
    destroy=extend_schema(
        summary="Delete a book",
        description="Remove a book from the library.",
    ),
)
class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    pagination_class = BookPagination
    filter_backends = [SearchFilter]
    search_fields = ["title", "author"]

    def get_queryset(self):
        queryset = super().get_queryset()

        genre = self.request.query_params.get("genre")
        year = self.request.query_params.get("year")

        if genre:
            queryset = queryset.filter(genre__iexact=genre)

        if year:
            try:
                year = int(year)
            except ValueError:
                raise ValidationError({
                    "year": "Year must be an integer."
                })

            queryset = queryset.filter(year=year)

        return queryset
