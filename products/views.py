
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Avg, Count
from django.core.paginator import Paginator

from .models import Product, Category, Review
from .forms import ReviewForm


def home(request):
    return render(request, "home.html")


def products(request):

    category_id = request.GET.get("category")

    search_query = (
        request.GET.get("search")
        or request.GET.get("q", "")
    ).strip()

    sort_by = request.GET.get("sort", "")

    product_list = (
        Product.objects
        .select_related("category")
        .all()
        .order_by("id")
    )

    # Filter by category
    if category_id:
        try:
            category_id = int(category_id)
            product_list = product_list.filter(
                category_id=category_id
            )
        except ValueError:
            category_id = ""

    # Search products by name
    if search_query:
        product_list = product_list.filter(
            name__icontains=search_query
        )

    # Sort products
    sort_options = {
        "price_low": "price",
        "price_high": "-price",
        "name": "name",
    }

    if sort_by in sort_options:
        product_list = product_list.order_by(
            sort_options[sort_by],
            "id"
        )

    # Pagination: 8 products per page
    paginator = Paginator(product_list, 8)

    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()

    # Preserve filters when changing pages
    query_params = request.GET.copy()
    query_params.pop("page", None)

    return render(request, "products.html", {
        "products": page_obj,
        "page_obj": page_obj,
        "categories": categories,
        "search_query": search_query,
        "sort_by": sort_by,
        "selected_category": category_id,
        "query_params": query_params,
    })


def product_detail(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    # Find the logged-in user's existing review
    existing_review = None

    if request.user.is_authenticated:
        existing_review = Review.objects.filter(
            product=product,
            user=request.user
        ).first()

    # Get all reviews for this product
    reviews = (
        Review.objects
        .filter(product=product)
        .select_related("user")
        .order_by("-created_at")
    )

    # Calculate average rating and review count
    review_summary = reviews.aggregate(
        average_rating=Avg("rating"),
        total_reviews=Count("id")
    )

    # Handle review submission
    if request.method == "POST":

        if not request.user.is_authenticated:
            return redirect("login")

        form = ReviewForm(
            request.POST,
            instance=existing_review
        )

        if form.is_valid():

            review = form.save(commit=False)
            review.user = request.user
            review.product = product
            review.save()

            return redirect(
                "product_detail",
                product_id=product.id
            )

    else:

    # Load existing review into the form
     if existing_review:
        form = ReviewForm(
            instance=existing_review,
            initial={
                "rating": existing_review.rating,
                "comment": existing_review.comment,
            }
        )
     else:
        form = ReviewForm()

    return render(request, "product_detail.html", {
        "product": product,
        "reviews": reviews,
        "average": review_summary["average_rating"],
        "review_count": review_summary["total_reviews"],
        "form": form,
        "existing_review": existing_review,
    })
