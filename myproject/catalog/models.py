from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

class Product(models.Model):
    name = models.CharField(max_length=200, unique=True)
    ingredients = models.TextField(blank=True)
    create_date = models.DateField(null=True, blank=True)
    expire_date = models.DateField(null=True, blank=True)
    # optional product image
    image = models.ImageField(upload_to="product_images/", null=True, blank=True)

    def average_rating(self):
        qs = self.reviews.all()
        if not qs.exists():
            return None
        return round(sum([r.rating for r in qs]) / qs.count(), 2)

    def __str__(self):
        return self.name

class Review(models.Model):
    product = models.ForeignKey(Product, related_name="reviews", on_delete=models.CASCADE)
    reviewer_name = models.CharField(max_length=100, default="Anonymous")
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.product.name} - {self.rating}"
