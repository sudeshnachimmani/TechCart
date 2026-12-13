
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F
from django.shortcuts import render, redirect, get_object_or_404

from cart.models import Cart
from products.models import Product
from .models import Order, OrderItem


@login_required
def checkout(request):

    if request.method == "POST":

        try:
            with transaction.atomic():

                cart_items = list(
                    Cart.objects.filter(
                        user=request.user
                    ).select_related("product")
                )

                if not cart_items:
                    messages.warning(request, "Your cart is empty.")
                    return redirect("cart")

                total = Decimal("0.00")

                # Check and reduce stock safely
                for item in cart_items:

                    updated = Product.objects.filter(
                        id=item.product_id,
                        stock__gte=item.quantity
                    ).update(
                        stock=F("stock") - item.quantity
                    )

                    if updated == 0:
                        raise ValueError(
                            f"Insufficient stock for {item.product.name}."
                        )

                    total += item.product.price * item.quantity

                # Create order
                order = Order.objects.create(
                    user=request.user,
                    total=total
                )

                # Create historical order items
                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        product_name=item.product.name,
                        quantity=item.quantity,
                        price=item.product.price
                    )

                # Clear user's cart
                Cart.objects.filter(user=request.user).delete()

            messages.success(
                request,
                "Your order was placed successfully."
            )

            return redirect("success")

        except ValueError as error:
            messages.error(request, str(error))
            return redirect("cart")

    # GET request: retrieve cart items
    cart_items = list(
        Cart.objects.filter(
            user=request.user
        ).select_related("product")
    )

    if not cart_items:
        messages.warning(request, "Your cart is empty.")
        return redirect("cart")

    # Check stock before displaying checkout page
    for item in cart_items:
        if item.quantity > item.product.stock:
            messages.error(
                request,
                f"Insufficient stock for {item.product.name}. "
                "Please update your cart."
            )
            return redirect("cart")

    total = sum(
        (item.product.price * item.quantity for item in cart_items),
        Decimal("0.00")
    )

    return render(request, "orders/checkout.html", {
        "cart_items": cart_items,
        "total": total
    })



@login_required
def success(request):
    return render(request, "orders/success.html")


@login_required
def order_history(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(request, "orders/order_history.html", {
        "orders": orders
    })


@login_required
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    items = OrderItem.objects.filter(order=order)

    return render(request, "orders/order_detail.html", {
        "order": order,
        "items": items
    })
