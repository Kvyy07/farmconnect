"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from accounts.views import register
from marketplace.views import product_add, product_delete, product_edit, product_list
from marketplace.views import my_orders, order_place
from marketplace.views import farmer_orders
from marketplace.views import price_check
from marketplace.views import dashboard

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/register/", register, name="register"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("products/add/", product_add, name="product_add"),
    path("products/<int:pk>/edit/", product_edit, name="product_edit"),
    path("products/<int:pk>/delete/", product_delete, name="product_delete"),
    path("", product_list, name="product_list"),
    path("products/<int:pk>/order/", order_place, name="order_place"),
    path("orders/", my_orders, name="my_orders"),
    path("orders/received/", farmer_orders, name="farmer_orders"),
    path("price/", price_check, name="price_check"),
    path("dashboard/", dashboard, name="dashboard"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
