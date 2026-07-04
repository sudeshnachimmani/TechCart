from django.shortcuts import render, redirect
from cart.models import Cart
from .models import Order, OrderItem
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404


def checkout(request):

    cart_items = Cart.objects.filter(user=request.user)

    total = 0

    for item in cart_items:
        total += item.product.price * item.quantity

    if request.method == "POST":

        order = Order.objects.create(
            user=request.user,
            total=total
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )
            item.product.stock -= item.quantity
            item.product.save()

        cart_items.delete()

        return redirect("success")

    return render(request, "orders/checkout.html", {
        "cart_items": cart_items,
        "total": total
    })


def success(request):
    return render(request, "orders/success.html")

from django.contrib.auth.decorators import login_required

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "orders/order_history.html", {
        "orders": orders
    })

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    items = OrderItem.objects.filter(order=order)

    return render(request, "orders/order_detail.html", {
        "order": order,
        "items": items,
    })