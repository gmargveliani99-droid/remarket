from django.urls import path

from . import views

app_name = "marketplace"

urlpatterns = [
    path("", views.listing_list, name="listing_list"),
    path("discounted/", views.discounted_list, name="discounted_list"),
    path("sold/", views.sold_list, name="sold_list"),
    path("dashboard/", views.my_dashboard, name="dashboard"),
    path("listings/new/", views.listing_create, name="listing_create"),
    path("listings/<int:pk>/", views.listing_detail, name="listing_detail"),
    path("listings/<int:pk>/edit/", views.listing_update, name="listing_update"),
    path("listings/<int:pk>/delete/", views.listing_delete, name="listing_delete"),
    path("listings/<int:pk>/buy/", views.listing_buy, name="listing_buy"),
]