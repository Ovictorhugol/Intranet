"""Inicia apenas a prévia integrada, com banco de demonstração independente."""
import os
import sys
from django.core.management import execute_from_command_line

if __name__ == "__main__":
    os.environ["DJANGO_SETTINGS_MODULE"] = "portal.previa"
    execute_from_command_line(sys.argv)
