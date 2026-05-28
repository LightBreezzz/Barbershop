from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Review(models.Model):
    author_name = models.CharField("Имя клиента", max_length=150)
    rating = models.PositiveSmallIntegerField(
        "Оценка",
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    text = models.TextField("Текст отзыва")
    photo = models.ImageField("Фото", upload_to="reviews/", blank=True)
    is_published = models.BooleanField("Опубликован", default=False)
    created_at = models.DateTimeField("Дата", auto_now_add=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        ordering = ["order", "-created_at"]

    def __str__(self):
        return f"{self.author_name} — {self.rating}★"
