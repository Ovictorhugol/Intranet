import json
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from atalhos.models import Link
from atalhos.forms import LinkForm


class Command(BaseCommand):
    help = "Carrega uma vez o JSON inicial de demonstração, sem conexão de rede."

    @transaction.atomic
    def handle(self, **options):
        if Link.objects.exists():
            raise CommandError("Prévia já preenchida. Nenhum link foi substituído.")
        arquivo = Path(__file__).resolve().parents[4] / "Gerenciador de links" / "src" / "catalog.initial.json"
        dados = json.loads(arquivo.read_text(encoding="utf-8-sig"))
        nomes = {"eaglesoft":"Eaglesoft", "excel":"Excel", "modulos":"Módulos", "notificacao":"Notificação",
                 "onedrive":"OneDrive", "outlook":"Outlook", "powerpoint":"PowerPoint", "suporte":"Suporte TI",
                 "teams":"Teams", "wareline":"Wareline Web", "word":"Word"}
        for item in dados["links"]:
            if "audience" in item and item["audience"] != {"type":"all"}:
                continue
            icone = Path(item["logo"]).stem
            form = LinkForm({"nome":nomes.get(icone, item["name"]), "categoria":item["category"],
                             "icone":icone, "descricao":item["description"], "endereco":item["url"],
                             "rapido":icone in {"outlook","teams","wareline","suporte"}, "publico":"geral", "versao":0})
            if not form.is_valid():
                raise CommandError("Item inválido na amostra. Confira os campos " + ", ".join(form.errors))
            link = form.save(commit=False)
            link.publicar()
            link.save()
        self.stdout.write(f"{Link.objects.count()} atalhos de exemplo carregados.")
