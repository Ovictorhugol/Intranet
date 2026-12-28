"""Eventos operacionais sem conteúdo livre de requisições ou exceções."""
import logging


class FormatoSeguro(logging.Formatter):
    def format(self, record):
        origem = record.name.partition(".")[0]
        if origem not in {"django", "portal", "atalhos"}:
            origem = "sistema"
        nivel = logging.getLevelName(record.levelno) if record.levelno in (10, 20, 30, 40, 50) else "LOG"
        status = getattr(record, "status_code", None)
        http = f" http={status}" if type(status) is int and 100 <= status <= 599 else ""
        return f"{self.formatTime(record)} {nivel} {origem}{http}"
