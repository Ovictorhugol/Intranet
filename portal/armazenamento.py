"""A prévia não aceita anexos até existir inspeção e armazenamento isolado."""
from django.core.files.storage import Storage


class AnexosBloqueados(Storage):
    def _negar(self, *args, **kwargs):
        raise PermissionError("Anexos indisponíveis na prévia.")

    open = save = delete = exists = url = path = _negar
