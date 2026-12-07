from django import forms

from .models import Listing


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = [
            "title",
            "category",
            "tags",
            "description",
            "price",
            "discount_price",
            'image'
            
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "tags": forms.CheckboxSelectMultiple(),
        }

    def clean(self):
        cleaned_data = super().clean()
        price = cleaned_data.get("price")
        discount_price = cleaned_data.get("discount_price")

        if price is not None and price <= 0:
            self.add_error("price", "Price must be greater than zero.")

        if discount_price is not None:
            if discount_price <= 0:
                self.add_error("discount_price", "Discount price must be greater than zero.")
            elif price is not None and discount_price >= price:
                self.add_error(
                    "discount_price",
                    "Discount price must be lower than the original price.",
                )

        return cleaned_data