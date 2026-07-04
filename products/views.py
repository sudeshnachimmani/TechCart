from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Avg

from .models import Product, Category, Review
from .forms import ReviewForm


def home(request):
    return render(request, "home.html")


def products(request):

    category_id = request.GET.get("category")
    search_query = request.GET.get("search")

    products = Product.objects.all()

    # Filter by category
    if category_id:
        products = products.filter(category_id=category_id)

    # 🔍 SEARCH FEATURE (ADD THIS PART)
    if search_query:
        products = products.filter(name__icontains=search_query)

    categories = Category.objects.all()

    return render(request, "products.html", {
        "products": products,
        "categories": categories,
        "search_query": search_query
    })
@login_required
def product_detail(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    # ✅ Get existing review of this user (for update instead of duplicate)
    existing_review = Review.objects.filter(
        product=product,
        user=request.user
    ).first()

    # All reviews
    reviews = Review.objects.filter(product=product)

    # Average rating
    average = reviews.aggregate(Avg("rating"))

    # Handle review form submission
    if request.method == "POST":

        form = ReviewForm(request.POST)

        if form.is_valid():

            # ✅ If review already exists → UPDATE it
            if existing_review:
                existing_review.rating = form.cleaned_data["rating"]
                existing_review.comment = form.cleaned_data["comment"]
                existing_review.save()

            # ✅ Else CREATE new review
            else:
                review = form.save(commit=False)
                review.user = request.user
                review.product = product
                review.save()

            return redirect("product_detail", product.id)

    else:
        form = ReviewForm()

    return render(request, "product_detail.html", {
        "product": product,
        "reviews": reviews,
        "average": average["rating__avg"],
        "form": form
    })

def add_to_cart(request, product_id):

    cart = request.session.get("cart", {})

    product_id_str = str(product_id)

    if product_id_str in cart:
        cart[product_id_str] += 1
    else:
        cart[product_id_str] = 1

    request.session["cart"] = cart

    return redirect("cart")

def cart(request):

    cart = request.session.get("cart", {})

    products = []
    total = 0

    for product_id, quantity in cart.items():

        product = get_object_or_404(Product, id=product_id)

        product.quantity = quantity
        product.total_price = product.price * quantity

        total += product.total_price
        products.append(product)

    return render(request, "cart.html", {
        "products": products,
        "total": total
    })


def checkout(request):

    cart = request.session.get("cart", {})

    if not cart:
        return redirect("cart")

    total = 0

    for product_id, quantity in cart.items():

        product = Product.objects.get(id=product_id)
        total += product.price * quantity

    # clear cart after order
    request.session["cart"] = {}

    return render(request, "checkout.html", {
        "total": total
    })