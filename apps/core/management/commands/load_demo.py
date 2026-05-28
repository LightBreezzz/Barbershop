from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Загрузить демо-данные из fixtures/demo_data.json"

    def add_arguments(self, parser):
        parser.add_argument(
            "--flush",
            action="store_true",
            help="Очистить БД перед загрузкой (осторожно: удалит все данные)",
        )

    def handle(self, *args, **options):
        if options["flush"]:
            self.stdout.write(self.style.WARNING("Очистка базы данных..."))
            call_command("flush", interactive=False)

        call_command("loaddata", "fixtures/demo_data.json")
        self.stdout.write(self.style.SUCCESS("Демо-данные загружены."))
        self.stdout.write("Сайт: http://127.0.0.1:8000/")
        self.stdout.write("Админка: http://127.0.0.1:8000/admin/")
