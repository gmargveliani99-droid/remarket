from django.shortcuts import render

# Create your views here.
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ListingForm
from .models import ActivityLog, Category, Listing


def _base_active_queryset(request):
    qs = (
        Listing.objects.filter(status=Listing.Status.ACTIVE)
        .select_related("category", "seller")
        .prefetch_related("tags")
    )
    category_slug = request.GET.get("category")
    if category_slug:
        qs = qs.filter(category__slug=category_slug)
    return qs


def listing_list(request):
    listings = _base_active_queryset(request)
    categories = Category.objects.all()
    return render(
        request,
        "marketplace/listing_list.html",
        {
            "listings": listings,
            "categories": categories,
            "selected_category": request.GET.get("category", ""),
            "page_title": "Active Listings",
        },
    )


def discounted_list(request):
    listings = _base_active_queryset(request).filter(
        discount_price__isnull=False,
        discount_price__gt=Decimal("0.00"),
        discount_price__lt=F("price"),
    )
    categories = Category.objects.all()
    return render(
        request,
        "marketplace/listing_list.html",
        {
            "listings": listings,
            "categories": categories,
            "selected_category": request.GET.get("category", ""),
            "page_title": "Discounted Items",
        },
    )


def sold_list(request):
    listings = (
        Listing.objects.filter(status=Listing.Status.SOLD)
        .select_related("category", "seller", "buyer")
        .prefetch_related("tags")
    )
    return render(
        request,
        "marketplace/sold_list.html",
        {
            "listings": listings,
            "page_title": "Sold Items Archive",
        },
    )


def listing_detail(request, pk):
    listing = get_object_or_404(
        Listing.objects.select_related("category", "seller", "buyer").prefetch_related("tags"),
        pk=pk,
    )
    logs = listing.logs.all()[:10]
    return render(
        request,
        "marketplace/listing_detail.html",
        {"listing": listing, "logs": logs},
    )


@login_required
def my_dashboard(request):
    my_listings = Listing.objects.filter(seller=request.user).select_related("category")
    my_purchases = Listing.objects.filter(buyer=request.user).select_related("category", "seller")
    recent_logs = ActivityLog.objects.filter(
        Q(listing__seller=request.user) | Q(listing__buyer=request.user)
    ).select_related("listing")[:15]

    return render(
        request,
        "marketplace/dashboard.html",
        {
            "my_listings": my_listings,
            "my_purchases": my_purchases,
            "recent_logs": recent_logs,
        },
    )


@login_required
def listing_create(request):
    if request.method == "POST":
        form = ListingForm(request.POST)
        form = ListingForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.seller = request.user
            listing.save()
            form.save_m2m()
            messages.success(request, "Listing published.")
            return redirect("marketplace:listing_detail", pk=listing.pk)
    else:
        form = ListingForm()

    return render(
        request,
        "marketplace/listing_form.html",
        {"form": form, "form_title": "Create Listing", "submit_label": "Publish Listing"},
    )


@login_required
def listing_update(request, pk):
    listing = get_object_or_404(Listing, pk=pk, seller=request.user)
    form = ListingForm(request.POST, request.FILES, instance=listing)
    if request.method == "POST":
        form = ListingForm(request.POST, instance=listing)
        if form.is_valid():
            form.save()
            messages.success(request, "Listing updated.")
            return redirect("marketplace:listing_detail", pk=listing.pk)
    else:
        form = ListingForm(instance=listing)

    return render(
        request,
        "marketplace/listing_form.html",
        {"form": form, "form_title": "Edit Listing", "submit_label": "Save Changes"},
    )


@login_required
def listing_delete(request, pk):
    listing = get_object_or_404(Listing, pk=pk, seller=request.user)
    if request.method == "POST":
        listing.delete()
        messages.info(request, "Listing deleted.")
        return redirect("marketplace:listing_list")

    return render(
        request,
        "marketplace/listing_confirm_delete.html",
        {"listing": listing},
    )


@login_required
def listing_buy(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if request.method == "POST":
        if listing.status == Listing.Status.SOLD:
            messages.warning(request, "This item is already sold.")
        elif listing.seller == request.user:
            messages.warning(request, "You cannot buy your own listing.")
        else:
            listing.status = Listing.Status.SOLD
            listing.buyer = request.user
            listing.save()
            messages.success(request, f"You bought '{listing.title}'.")
    return redirect("marketplace:listing_detail", pk=listing.pk)