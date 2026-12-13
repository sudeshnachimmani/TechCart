
from decimal import Decimal

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase

from products.models import Category, Product
from .models import Cart


class CartTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="rahul",
            password="TestPassword123"
        )

        self.category = Category.objects.create(
            name="Laptops"
        )

        self.product = Product.objects.create(
            name="HP Pavilion 15 Laptop",
            category=self.category,
            brand="HP",
            description="Test laptop",
            price=Decimal("58999.00"),
            stock=5
        )

    def test_cart_creation(self):
        cart_item = Cart.objects.create(
            user=self.user,
            product=self.product,
            quantity=2
        )

        self.assertEqual(cart_item.quantity, 2)
        self.assertEqual(
            cart_item.total_price,
            Decimal("117998.00")
        )

    def test_cart_quantity_must_be_at_least_one(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Cart.objects.create(
                    user=self.user,
                    product=self.product,
                    quantity=0
                )

    def test_same_user_cannot_add_duplicate_product_entries(self):
        Cart.objects.create(
            user=self.user,
            product=self.product,
            quantity=1
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Cart.objects.create(
                    user=self.user,
                    product=self.product,
                    quantity=2
                )

    def test_different_users_can_add_same_product(self):
        another_user = User.objects.create_user(
            username="priya",
            password="TestPassword123"
        )

        Cart.objects.create(
            user=self.user,
            product=self.product,
            quantity=2
        )

        Cart.objects.create(
            user=another_user,
            product=self.product,
            quantity=3
        )

        self.assertEqual(Cart.objects.count(), 2)

    def test_cart_item_belongs_to_correct_user(self):
        cart_item = Cart.objects.create(
            user=self.user,
            product=self.product,
            quantity=1
        )

        self.assertEqual(cart_item.user.username, "rahul")

    def test_cart_page_loads_for_logged_in_user(self):
        self.client.force_login(self.user)

        response = self.client.get("/cart/")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["has_unavailable_stock"])

    def test_cart_detects_insufficient_stock(self):
        Cart.objects.create(
            user=self.user,
            product=self.product,
            quantity=5
        )

        self.product.stock = 2
        self.product.save()

        self.client.force_login(self.user)

        response = self.client.get("/cart/")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["has_unavailable_stock"])
