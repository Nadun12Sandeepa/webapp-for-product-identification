from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.index, name="index"),
    path("product/<int:pk>/", views.product_detail, name="product_detail"),
    path("product/<int:pk>/add_review/", views.add_review, name="add_review"),
    path("upload-detect/", views.upload_and_detect, name="upload_detect"),
    path("create-product/", views.create_product, name="create_product"),
]
