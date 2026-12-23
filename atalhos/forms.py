from urllib.parse import urlsplit, parse_qsl
from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from .models import Link

ICONES = {"": "Iniciais do nome", "eaglesoft": "Eaglesoft", "excel": "Excel",
          "modulos": "Módulos", "notificacao": "Notificação", "onedrive": "OneDrive",
          "outlook": "Outlook", "powerpoint": "PowerPoint", "suporte": "Suporte TI",
          "teams": "Teams", "wareline": "Wareline", "word": "Word"}


class LinkForm(forms.ModelForm):
    versao = forms.IntegerField(min_value=0, widget=forms.HiddenInput, initial=0)
    icone = forms.ChoiceField(label="Ícone", choices=ICONES, required=False)
    endereco = forms.CharField(label="Endereço web", max_length=1000, widget=forms.URLInput(
        attrs={"placeholder": "https://exemplo.com.br"}))

    class Meta:
        model = Link
        fields = ("nome", "endereco", "descricao", "categoria", "icone", "publico", "rapido")
        labels = {"descricao": "Descrição", "publico": "Quem pode ver",
                  "rapido": "Exibir nos acessos rápidos do mural"}
        widgets = {"categoria": forms.TextInput(attrs={"list": "categorias", "placeholder": "Escolha ou digite uma categoria"}),
                   "descricao": forms.Textarea(attrs={"rows": 2})}

    def clean_endereco(self):
        url = self.cleaned_data["endereco"]
        URLValidator(schemes=["http", "https"])(url)
        partes = urlsplit(url)
        if partes.username is not None or partes.fragment or any(
                nome.lower() not in {"omkt", "ui", "edit_requested"} for nome, _ in
                parse_qsl(partes.query, keep_blank_values=True)):
            raise ValidationError("Use um endereço direto, sem credenciais, fragmentos ou parâmetros privados.")
        return url

    def clean_categoria(self):
        valor = self.cleaned_data["categoria"]
        if valor.casefold() in {"todos", "todas"}:
            raise ValidationError("Use o nome de uma categoria específica.")
        return valor
