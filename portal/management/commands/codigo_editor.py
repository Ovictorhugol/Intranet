from datetime import timedelta
from hashlib import sha256
from secrets import token_urlsafe

from django.core.management.base import BaseCommand
from django.utils import timezone

from portal.models import ConviteLocal


class Command(BaseCommand):
    help = "Emite um único código temporário para o editor da demonstração local."

    def run_from_argv(self, argv):
        if not self.stdout.isatty():
            raise SystemExit("Abra um terminal interativo sem redirecionar a saída.")
        return super().run_from_argv(argv)

    def handle(self, **options):
        codigo = token_urlsafe(18)
        ConviteLocal.objects.update_or_create(
            pk=1, defaults={"resumo": sha256(codigo.encode()).hexdigest(),
                            "validade": timezone.now() + timedelta(minutes=5)}
        )
        self.stdout.write(codigo)
