from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection
from portal.models import Aviso


class Command(BaseCommand):
    help = "Confere a persistência de um marcador fictício no ensaio sem rede."

    def handle(self, **options):
        if settings.SETTINGS_MODULE != "portal.ensaio" or connection.vendor != "sqlite":
            raise CommandError("Comando exclusivo do ensaio SQLite isolado.")
        _, criado = Aviso.objects.get_or_create(
            titulo="Ensaio de persistência", publicado=False, geral=False,
            defaults={"texto": "Dado fictício", "setor": "TI", "categoria": "servico"},
        )
        self.stdout.write("Marcador criado." if criado else "Marcador persistiu.")
