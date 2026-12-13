
from decimal import Decimal

from django.db import models
from django.db.models import Q
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Category(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Product(models.Model):
    CATEGORY_CHOICES = [
        ("Mobile", "Mobile"),
        ("Laptop", "Laptop"),
        ("Accessory", "Accessory"),
    ]

    name = models.CharField(max_length=200)

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE
    )

    brand = models.CharField(max_length=100)
    description = models.TextField()

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))]
    )

    stock = models.IntegerField(
        validators=[MinValueValidator(0)]
    )

    image = models.ImageField(
        upload_to="products/",
        blank=True,
        null=True
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(price__gte=0),
                name="products_price_nonnegative"
            ),
            models.CheckConstraint(
                condition=Q(stock__gte=0),
                name="products_stock_nonnegative"
            ),
        ]

    def __str__(self):
        return self.name


class Review(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    rating = models.IntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(rating__gte=1) & Q(rating__lte=5),
                name="reviews_rating_1_to_5"
            ),
            models.UniqueConstraint(
                fields=["user", "product"],
                name="reviews_unique_user_product"
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"
