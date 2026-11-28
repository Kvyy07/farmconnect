from django import forms

from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "category", "price_per_kg", "quantity_kg", "image"]


class OrderForm(forms.Form):
    quantity_kg = forms.IntegerField(min_value=1, label="Quantity (kg)")