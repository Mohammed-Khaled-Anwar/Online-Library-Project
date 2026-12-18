from django.conf import settings
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models


class Book(models.Model):
    class Category(models.TextChoices):
        FICTION = "Fiction", "Fiction"
        SELF_DEVELOPMENT = "Self-development", "Self-development"
        BUSINESS = "Business", "Business"
        CLASSIC_LITERATURE = "Classic literature", "Classic literature"
        SCIENCE = "Science", "Science"
        HISTORY = "History", "History"
        TECHNOLOGY = "Technology", "Technology"
        FINANCE = "Finance", "Finance"

    class Status(models.TextChoices):
        AVAILABLE = "Available", "Available"
        BORROWED = "Borrowed", "Borrowed"

    title = models.CharField(
        max_length=100,
        validators=[MinLengthValidator(2)],
    )
    author = models.CharField(
        max_length=100,
        validators=[
            RegexValidator(
                regex=r"^[A-Za-z .-]+$",
                message="Author may contain only letters, spaces, dots, and hyphens.",
            )
        ],
    )
    category = models.CharField(max_length=30, choices=Category.choices)
    description = models.TextField(
        max_length=500,
        validators=[MinLengthValidator(20)],
    )
    status = models.CharField(
        max_length=9,
        choices=Status.choices,
        default=Status.AVAILABLE,
    )
    borrowed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="borrowed_books",
    )
    borrow_date = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="created_books",
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(status="Available", borrowed_by__isnull=True)
                    | models.Q(status="Borrowed", borrowed_by__isnull=False)
                ),
                name="book_status_borrower_consistent",
            ),
        ]

    def __str__(self):
        return self.title
