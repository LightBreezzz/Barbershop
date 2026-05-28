from django.db import models


class ServiceCategory(models.Model):
    name = models.CharField("Категория", max_length=100)
    slug = models.SlugField("URL-имя", unique=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Категория услуг"
        verbose_name_plural = "Категории услуг"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class Service(models.Model):
    category = models.ForeignKey(
        ServiceCategory,
        on_delete=models.CASCADE,
        related_name="services",
        verbose_name="Категория",
    )
    name = models.CharField("Название", max_length=200)
    description = models.TextField("Описание", blank=True)
    price = models.DecimalField("Цена (₽)", max_digits=6, decimal_places=0)
    duration_minutes = models.PositiveSmallIntegerField("Длительность (мин)", default=30)
    image = models.ImageField("Фото", upload_to="services/", blank=True)
    is_active = models.BooleanField("Активна", default=True)

    class Meta:
        verbose_name = "Услуга"
        verbose_name_plural = "Услуги"
        ordering = ["category__order", "name"]

    def __str__(self):
        return f"{self.name} — {self.price} ₽"


class Product(models.Model):
    name = models.CharField("Товар", max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField("Цена (₽)", max_digits=6, decimal_places=0)
    image = models.ImageField("Фото", upload_to="products/", blank=True)
    is_hit = models.BooleanField("Хит", default=False)
    is_new = models.BooleanField("Новинка", default=False)
    stock = models.PositiveSmallIntegerField("В наличии", default=0)
    is_active = models.BooleanField("В каталоге", default=True)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ["-is_hit", "-is_new", "name"]

    def __str__(self):
        return self.name
