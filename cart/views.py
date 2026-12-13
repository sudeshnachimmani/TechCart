
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages

from products.models import Product
from .models import Cart


@login_required
@require_POST
def add_to_cart(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    if product.stock <= 0:
        messages.error(request, "Product is out of stock.")
        return redirect("product_detail", product_id=product.id)

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={"quantity": 1}
    )

    if not created:

        if cart_item.quantity < product.stock:
            cart_item.quantity += 1
            cart_item.save(update_fields=["quantity"])

            messages.success(request, "Cart updated.")

        else:
            messages.error(
                request,
                "Maximum available stock reached."
            )

    else:
        messages.success(request, "Product added to cart.")

    return redirect("cart")


@login_required
def cart(request):
    items = list(
        Cart.objects.filter(
            user=request.user
        ).select_related("product")
    )

    total = sum(item.total_price for item in items)

    has_unavailable_stock = False

    for item in items:
        item.stock_unavailable = item.quantity > item.product.stock

        if item.stock_unavailable:
            has_unavailable_stock = True

    return render(request, "cart.html", {
        "items": items,
        "total": total,
        "has_unavailable_stock": has_unavailable_stock,
    })

@login_required
@require_POST
def remove_from_cart(request, cart_id):

    item = get_object_or_404(
        Cart,
        id=cart_id,
        user=request.user
    )

    item.delete()

    messages.success(
        request,
        "Product removed from cart."
    )

    return redirect("cart")


@login_required
@require_POST
def increase_quantity(request, cart_id):

    item = get_object_or_404(
        Cart,
        id=cart_id,
        user=request.user
    )

    if item.quantity < item.product.stock:

        item.quantity += 1
        item.save(update_fields=["quantity"])

        messages.success(
            request,
            "Quantity increased."
        )

    else:
        messages.error(
            request,
            "No more stock available."
        )

    return redirect("cart")


@login_required
@require_POST
def decrease_quantity(request, cart_id):

    item = get_object_or_404(
        Cart,
        id=cart_id,
        user=request.user
    )

    if item.quantity > 1:

        item.quantity -= 1
        item.save(update_fields=["quantity"])

    else:
        item.delete()

    return redirect("cart")
