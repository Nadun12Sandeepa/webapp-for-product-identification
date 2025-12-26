from django import forms
from .models import Review, Product

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["reviewer_name", "rating", "text"]

class ImageUploadForm(forms.Form):
    image = forms.ImageField()

class ProductCreateForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "ingredients", "create_date", "expire_date", "image"]
        widgets = {
            "create_date": forms.DateInput(attrs={"type": "date"}),
            "expire_date": forms.DateInput(attrs={"type": "date"}),
        }
