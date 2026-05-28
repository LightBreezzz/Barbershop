# Сайт барбершопа (курсовой проект, Django 5)

Референс дизайна: [blackbone.ru](https://blackbone.ru).  
Стек: Django 5, SQLite, Bootstrap 5, crispy-forms, mail.ru SMTP (опционально).

## Быстрый старт

```bash
cd ~/projects/Barbershop
uv sync
cp .env.example .env
# Отредактируйте .env: SECRET_KEY, при необходимости EMAIL_USE_CONSOLE=True

uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py load_demo
uv run python manage.py runserver
```

| Страница | URL |
|----------|-----|
| Главная | http://127.0.0.1:8000/ |
| Админка | http://127.0.0.1:8000/admin/ |

## Установка (подробно)

### С uv (рекомендуется)

```bash
uv sync
```

Зависимости описаны в `pyproject.toml`, lock-файл — `uv.lock`.

### С pip

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Переменные окружения

```bash
cp .env.example .env
```

| Переменная | Назначение |
|------------|------------|
| `SECRET_KEY` | Секрет Django |
| `DEBUG` | `True` для разработки |
| `EMAIL_USE_CONSOLE` | `True` — письма в терминал (без SMTP) |
| `EMAIL_HOST_PASSWORD` | Пароль **приложения** mail.ru (не от ящика) |
| `ADMIN_BOOKING_EMAIL` | Куда слать уведомления о записях |

## Демо-данные

Файл `fixtures/demo_data.json`:

- 3 категории услуг, 6 услуг, 3 товара  
- 2 барбера, 6 свободных слотов для записи  
- 2 отзыва, 2 поста блога, блок «О нас», 2 филиала  

```bash
uv run python manage.py loaddata fixtures/demo_data.json
```

Или через команду-обёртку:

```bash
uv run python manage.py load_demo
```

Перезагрузить с нуля (удалит **все** данные БД, включая суперпользователя):

```bash
uv run python manage.py load_demo --flush
uv run python manage.py createsuperuser   # нужно заново после --flush
```

## Админка

Логин и пароль — те, что задали в `createsuperuser`.

В админке можно:

- редактировать услуги, товары, мастеров, слоты;  
- модерировать отзывы (`is_published`);  
- подтверждать / отменять записи, экспорт в CSV.

## Функции сайта

- Главная: услуги (аккордеон), товары, отзывы, блог, контакты  
- Онлайн-запись с выбором мастера и слота  
- Обратная связь (сохраняется в админке)  
- Письмо админу при новой записи; клиенту — при смене статуса в админке  

### Почта и ошибка SMTP 535

Mail.ru требует [пароль для внешних приложений](https://help.mail.ru/mail/security/protection/external).

Для локальной работы без SMTP в `.env`:

```env
EMAIL_USE_CONSOLE=True
```

Запись на сайте сохраняется даже если письмо не ушло.

## Структура проекта

```
Barbershop/
├── apps/
│   ├── core/          # главная, о нас, филиалы, блог, обращения
│   ├── services/      # услуги и товары
│   ├── bookings/      # мастера, слоты, записи
│   └── reviews/       # отзывы
├── barbershop_project/  # settings, urls
├── fixtures/demo_data.json
├── templates/
├── static/
├── manage.py
└── pyproject.toml
```

## Полезные команды

```bash
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py load_demo
uv run python manage.py runserver
uv run python manage.py collectstatic   # для продакшена
```

## Критерии готовности (курсовая)

- [x] `runserver` без ошибок  
- [x] Главная с секциями и адаптивом  
- [x] Запись в БД + уведомление (консоль или SMTP)  
- [x] Админка для всего контента  
- [x] `loaddata` / `load_demo` наполняет сайт  

## Лицензия

Учебный проект.
