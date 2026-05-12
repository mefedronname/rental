from django.db import models


class Equipment(models.Model):
    title = models.CharField(max_length=120)
    price_per_day = models.PositiveIntegerField(help_text="Цена аренды за 1 день (руб.)")
    description = models.TextField(blank=True)
    image = models.CharField(max_length=200, blank=True, help_text="Имя файла картинки из /static/images/")

    class Meta:
        ordering = ["title"]

    def __str__(self) -> str:
        return self.title


class RentalApplication(models.Model):
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name="applications")
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=30)
    rent_days = models.PositiveIntegerField(default=3)
    start_date = models.DateField()

    comment = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
