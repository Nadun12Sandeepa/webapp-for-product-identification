from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.conf import settings
from django.core.files.storage import default_storage
from .models import Product, Review
from .forms import ReviewForm, ImageUploadForm, ProductCreateForm
from .yolo_detector import detect_product_name
import os

def index(request):
    products = Product.objects.all()
    return render(request, "catalog/index.html", {"products": products})

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    reviews = product.reviews.order_by("-created_at")
    review_form = ReviewForm()
    return render(request, "catalog/product_detail.html", {
        "product": product,
        "reviews": reviews,
        "review_form": review_form
    })

def add_review(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            rev = form.save(commit=False)
            rev.product = product
            rev.save()
            return redirect(reverse("catalog:product_detail", args=[product.pk]))
    return redirect(reverse("catalog:product_detail", args=[product.pk]))

def upload_and_detect(request):
    """
    Upload image, run YOLO detection, try to find product by name from DB,
    show product info and allow adding a review.
    """
    detected_name = None
    product = None
    review_form = None
    uploaded_image_url = None
    if request.method == "POST":
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            image = form.cleaned_data["image"]
            # save to media/tmp_uploads
            save_dir = os.path.join(settings.MEDIA_ROOT, "tmp_uploads")
            os.makedirs(save_dir, exist_ok=True)
            save_path = os.path.join(save_dir, image.name)
            with default_storage.open(save_path, "wb+") as dest:
                for chunk in image.chunks():
                    dest.write(chunk)
            uploaded_image_url = settings.MEDIA_URL + "tmp_uploads/" + image.name

            # run detection
            detected_name = detect_product_name(save_path, conf=0.3)
            # optionally normalize name (strip, lower) depending on your DB
            if detected_name:
                # Try exact match first
                try:
                    product = Product.objects.get(name__iexact=detected_name)
                except Product.DoesNotExist:
                    # Try name contained in product name
                    product = Product.objects.filter(name__icontains=detected_name).first()
                # If still none, you can create a product entry on the fly OR show a 'not found' message
            review_form = ReviewForm()
    else:
        form = ImageUploadForm()
    return render(request, "catalog/upload_and_detect.html", {
        "form": form,
        "detected_name": detected_name,
        "product": product,
        "review_form": review_form,
        "uploaded_image_url": uploaded_image_url,
    })

def create_product(request):
    if request.method == "POST":
        form = ProductCreateForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("catalog:index")
    else:
        form = ProductCreateForm()
    return render(request, "catalog/create_product.html", {"form": form})
