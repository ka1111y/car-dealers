
import re

from rest_framework import serializers

from library.models import Book


class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            "id",
            "title",
            "author",
            "year",
            "genre",
            "isbn",
        ]

    def validate_isbn(self, value):
        isbn = re.sub(r"[-\s]", "", value).upper()

        if len(isbn) == 10:
            if not re.fullmatch(r"\d{9}[\dX]", isbn):
                raise serializers.ValidationError(
                    "ISBN-10 must contain 9 digits and a check character."
                )

            digits = [10 if char == "X" else int(char) for char in isbn]

            if sum(
                digit * weight
                for digit, weight in zip(digits, range(10, 0, -1))
            ) % 11:
                raise serializers.ValidationError(
                    "Invalid ISBN-10 checksum."
                )

        elif len(isbn) == 13:
            if not isbn.isdigit() or not isbn.startswith(("978", "979")):
                raise serializers.ValidationError(
                    "Invalid ISBN-13 format."
                )

            total = sum(
                int(digit) * (1 if index % 2 == 0 else 3)
                for index, digit in enumerate(isbn[:12])
            )

            check_digit = (10 - total % 10) % 10

            if check_digit != int(isbn[-1]):
                raise serializers.ValidationError(
                    "Invalid ISBN-13 checksum."
                )

        else:
            raise serializers.ValidationError(
                "ISBN must contain 10 or 13 characters (excluding hyphens)."
            )

        return isbn
