
from decimal import Decimal

from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .models import Category, Product, Review


class ProductTests(TestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name="Laptops"
        )

    def test_product_creation(self):
        product = Product.objects.create(
            name="HP Pavilion 15 Laptop",
            category=self.category,
            brand="HP",
            description="Test laptop",
            price=Decimal("58999.00"),
            stock=5
        )

        self.assertEqual(product.name, "HP Pavilion 15 Laptop")
        self.assertEqual(product.price, Decimal("58999.00"))
        self.assertEqual(product.stock, 5)

    def test_product_cannot_have_negative_stock(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Product.objects.create(
                    name="Invalid Laptop",
                    category=self.category,
                    brand="HP",
                    description="Invalid stock test",
                    price=Decimal("10000.00"),
                    stock=-1
                )

    def test_product_cannot_have_negative_price(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Product.objects.create(
                    name="Invalid Product",
                    category=self.category,
                    brand="Test",
                    description="Invalid price test",
                    price=Decimal("-100.00"),
                    stock=5
                )


class ReviewTests(TestCase):

    def setUp(self):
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

        self.user = User.objects.create_user(
            username="rahul",
            password="TestPassword123"
        )

    def test_review_creation(self):
        review = Review.objects.create(
            product=self.product,
            user=self.user,
            rating=5,
            comment="Excellent product"
        )

        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, "Excellent product")

    def test_review_rating_cannot_be_below_one(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Review.objects.create(
                    product=self.product,
                    user=self.user,
                    rating=0,
                    comment="Invalid rating"
                )

    def test_review_rating_cannot_exceed_five(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Review.objects.create(
                    product=self.product,
                    user=self.user,
                    rating=6,
                    comment="Invalid rating"
                )

    def test_user_cannot_review_same_product_twice(self):
        Review.objects.create(
            product=self.product,
            user=self.user,
            rating=5,
            comment="First review"
        )

        another_review = Review(
            product=self.product,
            user=self.user,
            rating=4,
            comment="Second review"
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                another_review.save()

    def test_different_users_can_review_same_product(self):
        another_user = User.objects.create_user(
            username="priya",
            password="TestPassword123"
        )

        Review.objects.create(
            product=self.product,
            user=self.user,
            rating=5,
            comment="Excellent"
        )

        Review.objects.create(
            product=self.product,
            user=another_user,
            rating=4,
            comment="Good product"
        )

        self.assertEqual(
            Review.objects.filter(product=self.product).count(),
            2
        )


class ProductListingTests(TestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name="Laptops"
        )

        self.other_category = Category.objects.create(
            name="Mobiles"
        )

        self.product1 = Product.objects.create(
            name="HP Pavilion Laptop",
            category=self.category,
            brand="HP",
            description="HP laptop",
            price=Decimal("50000.00"),
            stock=5
        )

        self.product2 = Product.objects.create(
            name="Dell Inspiron Laptop",
            category=self.category,
            brand="Dell",
            description="Dell laptop",
            price=Decimal("70000.00"),
            stock=5
        )

        self.product3 = Product.objects.create(
            name="Samsung Galaxy Mobile",
            category=self.other_category,
            brand="Samsung",
            description="Samsung mobile",
            price=Decimal("20000.00"),
            stock=10
        )

        for number in range(4, 12):
            Product.objects.create(
                name=f"Test Product {number}",
                category=self.category,
                brand="Test",
                description="Test product",
                price=Decimal("10000.00"),
                stock=5
            )

        self.url = reverse("products")

    def test_product_listing_page_loads(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertIn("products", response.context)

    def test_product_search_by_name(self):
        response = self.client.get(
            self.url,
            {"search": "HP"}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            list(response.context["products"]),
            [self.product1]
        )

    def test_product_search_using_q_parameter(self):
        response = self.client.get(
            self.url,
            {"q": "Samsung"}
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            list(response.context["products"]),
            [self.product3]
        )

    def test_category_filter(self):
        response = self.client.get(
            self.url,
            {"category": self.other_category.id}
        )

        self.assertEqual(response.status_code, 200)

        for product in response.context["products"]:
            self.assertEqual(
                product.category_id,
                self.other_category.id
            )

    def test_sort_products_by_lowest_price(self):
        response = self.client.get(
            self.url,
            {"sort": "price_low"}
        )

        self.assertEqual(response.status_code, 200)

        first_page_products = list(
            response.context["products"]
        )

        self.assertEqual(len(first_page_products), 8)

        self.assertEqual(
            first_page_products[0].price,
            Decimal("10000.00")
        )

        second_page_response = self.client.get(
            self.url,
            {
                "sort": "price_low",
                "page": 2
            }
        )

        second_page_products = list(
            second_page_response.context["products"]
        )

        self.assertEqual(
            second_page_products[0].price,
            Decimal("20000.00")
        )

        self.assertEqual(
            second_page_products[-1].price,
            Decimal("70000.00")
        )

    def test_product_pagination(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            len(response.context["products"]),
            8
        )

        self.assertTrue(
            response.context["page_obj"].has_next()
        )


class ProductDetailTests(TestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name="Laptops"
        )

        self.product = Product.objects.create(
            name="HP Pavilion Laptop",
            category=self.category,
            brand="HP",
            description="Test laptop",
            price=Decimal("50000.00"),
            stock=5
        )

        self.user = User.objects.create_user(
            username="rahul",
            password="TestPassword123"
        )

        self.url = reverse(
            "product_detail",
            args=[self.product.id]
        )

    def test_product_detail_page_loads(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context["product"],
            self.product
        )

    def test_authenticated_user_can_submit_review(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            {
                "rating": 5,
                "comment": "Excellent laptop"
            }
        )

        self.assertRedirects(
            response,
            self.url,
            fetch_redirect_response=False
        )

        self.assertEqual(
            Review.objects.filter(
                product=self.product,
                user=self.user
            ).count(),
            1
        )

    def test_user_can_update_existing_review(self):
        Review.objects.create(
            product=self.product,
            user=self.user,
            rating=4,
            comment="Good laptop"
        )

        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            {
                "rating": 5,
                "comment": "Excellent laptop"
            }
        )

        self.assertRedirects(
            response,
            self.url,
            fetch_redirect_response=False
        )

        review = Review.objects.get(
            product=self.product,
            user=self.user
        )

        self.assertEqual(review.rating, 5)
        self.assertEqual(review.comment, "Excellent laptop")

        self.assertEqual(
            Review.objects.filter(
                product=self.product
            ).count(),
            1
        )


    def test_existing_review_is_displayed_in_form(self):
        Review.objects.create(
            product=self.product,
            user=self.user,
            rating=4,
            comment="Good laptop"
        )

        self.client.force_login(self.user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        form = response.context["form"]

        self.assertEqual(
            form["rating"].value(),
            4
        )

        self.assertEqual(
            form["comment"].value(),
            "Good laptop"
        )



    def test_anonymous_user_cannot_submit_review(self):
        response = self.client.post(
            self.url,
            {
                "rating": 5,
                "comment": "Excellent laptop"
            }
        )

        self.assertRedirects(
            response,
            reverse("login"),
            fetch_redirect_response=False
        )

        self.assertEqual(
            Review.objects.filter(
                product=self.product
            ).count(),
            0
        )

    def test_review_rating_below_one_is_rejected(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            {
                "rating": 0,
                "comment": "Good laptop"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Review.objects.count(), 0)

    def test_review_rating_above_five_is_rejected(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            {
                "rating": 6,
                "comment": "Good laptop"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Review.objects.count(), 0)

    def test_short_review_comment_is_rejected(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            {
                "rating": 5,
                "comment": "OK"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].errors)
        self.assertEqual(Review.objects.count(), 0)

    def test_valid_review_is_saved(self):
        self.client.force_login(self.user)

        response = self.client.post(
            self.url,
            {
                "rating": 4,
                "comment": "Good laptop"
            }
        )

        self.assertRedirects(
            response,
            self.url,
            fetch_redirect_response=False
        )

        review = Review.objects.get(
            product=self.product,
            user=self.user
        )

        self.assertEqual(review.rating, 4)
        self.assertEqual(review.comment, "Good laptop")
