from django.db import models
from django.utils import timezone


class AboutPage(models.Model):
    """Текст блока «О нас» на главной (редактируется в админке)."""

    title = models.CharField("Заголовок", max_length=200, default="О нас")
    content = models.TextField("Текст")
    is_active = models.BooleanField("Показывать на сайте", default=True)

    class Meta:
        verbose_name = "Страница «О нас»"
        verbose_name_plural = "Страница «О нас»"

    def __str__(self):
        return self.title


class Branch(models.Model):
    """Филиал барбершопа (секция контактов)."""

    name = models.CharField("Название", max_length=150)
    address = models.CharField("Адрес", max_length=300)
    metro = models.CharField("Метро", max_length=100, blank=True)
    working_hours = models.CharField("Часы работы", max_length=100, default="10:00–22:00")
    phone = models.CharField("Телефон", max_length=30)
    map_url = models.URLField(
        "Ссылка на Яндекс.Карты",
        blank=True,
        help_text="Кнопка «Открыть в Яндекс.Картах»",
    )
    is_active = models.BooleanField("Активен", default=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "Филиал"
        verbose_name_plural = "Филиалы"
        ordering = ["order", "name"]

    def __str__(self):
        return self.name


class BlogPost(models.Model):
    title = models.CharField("Заголовок", max_length=250)
    slug = models.SlugField("URL-имя", unique=True)
    cover = models.ImageField("Обложка", upload_to="blog/", blank=True)
    excerpt = models.TextField("Краткое описание", max_length=500, blank=True)
    content = models.TextField("Текст", blank=True)
    published_at = models.DateTimeField("Дата публикации", default=timezone.now)
    is_published = models.BooleanField("Опубликован", default=True)

    class Meta:
        verbose_name = "Пост блога"
        verbose_name_plural = "Блог"
        ordering = ["-published_at"]

    def __str__(self):
        return self.title


class ContactMessage(models.Model):
    """Сообщения из формы обратной связи на странице контактов."""

    name = models.CharField("Имя", max_length=150)
    email = models.EmailField("Email")
    phone = models.CharField("Телефон", max_length=30, blank=True)
    message = models.TextField("Сообщение")
    created_at = models.DateTimeField("Получено", auto_now_add=True)
    is_processed = models.BooleanField("Обработано", default=False)

    class Meta:
        verbose_name = "Обращение"
        verbose_name_plural = "Обращения"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.created_at:%d.%m.%Y}"
