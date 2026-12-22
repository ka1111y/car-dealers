
from datetime import date

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Book(models.Model):
    title = models.CharField(
        max_length=255,
        verbose_name="Title",
        help_text="The title of the book.",
    )
    author = models.CharField(
        max_length=200,
        verbose_name="Author",
        help_text="The author of the book.",
    )
    year = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(date.today().year),
        ],
        verbose_name="Publication year",
        help_text="The year when the book was published.",
    )
    genre = models.CharField(
        max_length=100,
        verbose_name="Genre",
        help_text="The literary genre of the book.",
    )
    isbn = models.CharField(
        max_length=17,
        unique=True,
        verbose_name="ISBN",
        help_text="A unique ISBN-10 or ISBN-13 identifier.",
    )

    class Meta:
        ordering = ["title"]
        verbose_name = "Book"
        verbose_name_plural = "Books"

    def __str__(self):
        return f"{self.title} — {self.author}"
