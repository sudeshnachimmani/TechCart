
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from products.models import Category, Product
from cart.models import Cart
from .models import Order, OrderItem


class CheckoutTests(TestCase):

    def setUp(self):
        # Create a test customer
        self.user = User.objects.create_user(
            username="rahul",
            password="TestPassword123"
        )

        # Create a product category
        self.category = Category.objects.create(
            name="Laptops"
        )

        # Create a product
        self.product = Product.objects.create(
            name="HP Pavilion 15 Laptop",
            category=self.category,
            brand="HP",
            description="Test laptop",
            price=Decimal("58999.00"),
            stock=5
        )

        self.client.force_login(self.user)

    def test_checkout_success(self):
        """A successful checkout should create an order and reduce stock."""

        Cart.objects.create(
            user=self.user,
            product=self.product,
            quantity=2
        )

        response = self.client.post(reverse("checkout"))

        self.assertRedirects(
            response,
            reverse("success"),
            fetch_redirect_response=False
        )

        # Check that the order was created
        self.assertEqual(Order.objects.count(), 1)

        order = Order.objects.get(user=self.user)

        # Check the order total
        self.assertEqual(order.total, Decimal("117998.00"))

        # Check the order item
        item = OrderItem.objects.get(order=order)

        self.assertEqual(item.product_name, "HP Pavilion 15 Laptop")
        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.price, Decimal("58999.00"))
        self.assertEqual(item.subtotal, Decimal("117998.00"))

        # Check that stock was reduced
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

        # Check that the cart was cleared
        self.assertEqual(
            Cart.objects.filter(user=self.user).count(),
            0
        )

    def test_checkout_insufficient_stock(self):
        """Insufficient stock should not create an order or reduce stock."""

        Cart.objects.create(
            user=self.user,
            product=self.product,
            quantity=6
        )

        response = self.client.post(reverse("checkout"))

        self.assertRedirects(
            response,
            reverse("cart"),
            fetch_redirect_response=False
        )

        # No order should be created
        self.assertEqual(Order.objects.count(), 0)

        # Stock should remain unchanged
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 5)

        # Cart should remain unchanged
        cart_item = Cart.objects.get(user=self.user)
        self.assertEqual(cart_item.quantity, 6)

    def test_checkout_page_redirects_when_stock_is_insufficient(self):
        """Checkout page should redirect when cart quantity exceeds stock."""

        Cart.objects.create(
            user=self.user,
            product=self.product,
            quantity=6
        )

        response = self.client.get(reverse("checkout"))

        self.assertRedirects(
            response,
            reverse("cart"),
            fetch_redirect_response=False
        )

        self.assertEqual(Order.objects.count(), 0)

        cart_item = Cart.objects.get(user=self.user)
        self.assertEqual(cart_item.quantity, 6)

    def test_order_detail_cannot_be_viewed_by_another_user(self):
        """A customer must not access another customer's order."""

        order = Order.objects.create(
            user=self.user,
            total=Decimal("100.00")
        )

        another_user = User.objects.create_user(
            username="priya",
            password="TestPassword123"
        )

        self.client.force_login(another_user)

        response = self.client.get(
            reverse("order_detail", args=[order.id])
        )

        self.assertEqual(response.status_code, 404)


class OrderItemTests(TestCase):

    def test_order_item_subtotal(self):
        """The subtotal should equal price multiplied by quantity."""

        user = User.objects.create_user(
            username="arjun",
            password="TestPassword123"
        )

        order = Order.objects.create(
            user=user,
            total=Decimal("300.00")
        )

        item = OrderItem.objects.create(
            order=order,
            product=None,
            product_name="Test Product",
            quantity=3,
            price=Decimal("100.00")
        )

        self.assertEqual(item.subtotal, Decimal("300.00"))
