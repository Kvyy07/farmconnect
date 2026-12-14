from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Avg, DecimalField, F, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import OrderForm, ProductForm, ReviewForm
from .models import Order, Product
from .price_model import analyse



def product_list(request):
    query = request.GET.get("q", "").strip()
    products = (Product.objects.select_related("farmer")
                .annotate(rating=Avg("farmer__received_orders__review__rating"))
                .order_by("-created_at"))
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(farmer__location__icontains=query))
    return render(request, "marketplace/product_list.html",
                  {"products": products, "query": query})


@login_required
def product_add(request):
    if not request.user.is_farmer:
        raise PermissionDenied
    form = ProductForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        product = form.save(commit=False)
        product.farmer = request.user
        product.save()
        return redirect("product_list")
    return render(request, "marketplace/product_form.html", {"form": form})


@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk, farmer=request.user)
    form = ProductForm(request.POST or None, request.FILES or None, instance=product)
    if form.is_valid():
        form.save()
        return redirect("product_list")
    return render(request, "marketplace/product_form.html", {"form": form})


@login_required
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk, farmer=request.user)
    if request.method == "POST":
        product.delete()
        return redirect("product_list")
    return render(request, "marketplace/product_delete.html", {"product": product})


@login_required
def order_place(request, pk):
    if request.user.is_farmer:
        raise PermissionDenied
    product = get_object_or_404(Product, pk=pk)
    form = OrderForm(request.POST or None)
    if form.is_valid():
        quantity = form.cleaned_data["quantity_kg"]
        with transaction.atomic():
            updated = Product.objects.filter(pk=pk, quantity_kg__gte=quantity).update(
                quantity_kg=F("quantity_kg") - quantity)
            if updated:
                Order.objects.create(
                    customer=request.user, farmer=product.farmer, product=product,
                    product_name=product.name, price_per_kg=product.price_per_kg,
                    quantity_kg=quantity)
                return redirect("my_orders")
        form.add_error("quantity_kg", "Not enough stock.")
    return render(request, "marketplace/order_form.html",
                  {"form": form, "product": product})


@login_required
def my_orders(request):
    orders = request.user.orders.all()
    return render(request, "marketplace/my_orders.html", {"orders": orders})


@login_required
def farmer_orders(request):
    if not request.user.is_farmer:
        raise PermissionDenied
    if request.method == "POST":
        order = get_object_or_404(
            Order, pk=request.POST.get("order_id"), farmer=request.user)
        if order.status == Order.Status.PENDING:
            order.status = Order.Status.ACCEPTED
        elif order.status == Order.Status.ACCEPTED:
            order.status = Order.Status.DELIVERED
        order.save()
        return redirect("farmer_orders")
    orders = request.user.received_orders.select_related("customer")
    return render(request, "marketplace/farmer_orders.html", {"orders": orders})


@login_required
def add_review(request, pk):
    order = get_object_or_404(
        Order, pk=pk, customer=request.user,
        status=Order.Status.DELIVERED, review__isnull=True)
    form = ReviewForm(request.POST or None)
    if form.is_valid():
        review = form.save(commit=False)
        review.order = order
        review.save()
        return redirect("my_orders")
    return render(request, "marketplace/review_form.html",
                  {"form": form, "order": order})



@login_required
def price_check(request):
    if not request.user.is_farmer:
        raise PermissionDenied
    crop = request.GET.get("crop", "").strip().lower()
    result = analyse(crop) if crop else None
    return render(request, "marketplace/price_check.html",
                  {"crop": crop, "result": result})


@login_required
def dashboard(request):
    if not request.user.is_farmer:
        raise PermissionDenied
    orders = request.user.received_orders.all()
    delivered = orders.filter(status=Order.Status.DELIVERED)
    money = Sum(F("price_per_kg") * F("quantity_kg"),
                output_field=DecimalField(max_digits=12, decimal_places=2))
    rows = list(delivered.values("product_name")
                .annotate(kg=Sum("quantity_kg"), amount=money)
                .order_by("product_name"))
    demand = list(Order.objects.values("product_name")
                  .annotate(kg=Sum("quantity_kg"))
                  .order_by("-kg")[:5])
    context = {
        "earnings": delivered.aggregate(amount=money)["amount"] or 0,
        "delivered_count": delivered.count(),
        "pending_count": orders.filter(status=Order.Status.PENDING).count(),
        "by_product": rows,
        "chart_labels": [r["product_name"] for r in rows],
        "chart_values": [float(r["amount"]) for r in rows],
        "demand": demand,
    }
    
