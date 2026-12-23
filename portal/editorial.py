"""Edição do carrossel com identidade fictícia, exclusiva da demonstração local."""
from datetime import timedelta
from hashlib import sha256

from django import forms
from django.db import transaction
from django.http import HttpResponseForbidden
from django.middleware.csrf import rotate_token
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_POST

from .models import Aviso, ConviteLocal, Selecao

EDITOR = "Editor da demonstração"


class OrdemForm(forms.Form):
    versao = forms.IntegerField(min_value=0, widget=forms.HiddenInput)

    def __init__(self, avisos, atual, *args):
        super().__init__(*args)
        self.initial["versao"] = atual.pk if atual else 0
        opcoes = [(a.pk, f"{a.setor} · {a.titulo}") for a in avisos]
        ids = {pk for pk, _ in opcoes}
        ativos = [pk for pk in atual.ordem if pk in ids] if atual else []
        for i in range(3):
            self.fields[f"pos{i}"] = forms.TypedChoiceField(
                label=f"{i + 1}º destaque", required=False, coerce=int,
                choices=[("", "Sem destaque")] + opcoes,
                initial=ativos[i] if i < len(ativos) else "",
                error_messages={"invalid_choice": "Este aviso não está mais disponível."},
            )

    def clean(self):
        dados = super().clean()
        ids = [dados.get(f"pos{i}") for i in range(3)]
        self.ordem = [pk for pk in ids if pk]
        if not self.errors:
            if len(set(self.ordem)) != len(self.ordem):
                raise forms.ValidationError("Escolha um comunicado diferente para cada posição.")
            if ids[:len(self.ordem)] != self.ordem:
                raise forms.ValidationError("Preencha as posições em sequência, começando pela primeira.")
        return dados


@sensitive_post_parameters("codigo")
@require_http_methods(["GET", "POST"])
def entrar(request):
    if request.session.get("editor") == EDITOR:
        return redirect("editor")
    if request.method == "POST":
        codigo = request.POST.get("codigo", "").strip()
        usados = ConviteLocal.objects.filter(
            pk=1, resumo=sha256(codigo.encode()).hexdigest(), validade__gt=timezone.now()
        ).update(validade=timezone.now())
        if usados:
            request.session.flush()
            request.session["editor"] = EDITOR
            request.session.set_expiry(timezone.now() + timedelta(minutes=15))
            rotate_token(request)
            return redirect("editor")
        return render(request, "editor.html", {"erro": "Código inválido, vencido ou já utilizado."}, status=403)
    return render(request, "editor.html")


@require_POST
def sair(request):
    request.session.flush()
    rotate_token(request)
    return redirect("mural")


@require_http_methods(["GET", "POST"])
@transaction.atomic
def painel(request):
    if request.session.get("editor") != EDITOR:
        if request.method == "POST":
            return HttpResponseForbidden("Entre novamente para editar.")
        return redirect("entrar")
    avisos = list(Aviso.mural())
    atual = Selecao.atual()
    status = 200
    if request.method == "POST":
        form = OrdemForm(avisos, atual, request.POST)
        if form.is_valid():
            if form.cleaned_data["versao"] != (atual.pk if atual else 0):
                form.add_error(None, "A seleção mudou em outra aba. Recarregue o painel antes de salvar.")
                status = 409
            else:
                Selecao.objects.create(editor=EDITOR, ordem=form.ordem)
                request.session["salvo"] = True
                return redirect("editor")
        else:
            status = 400
    else:
        form = OrdemForm(avisos, atual)
    destaques = Selecao.resolver(avisos, atual)
    return render(request, "editor.html", {
        "form": form, "destaques": destaques, "atual": atual,
        "manual": atual and any(a.pk in atual.ordem for a in destaques),
        "salvo": request.session.pop("salvo", False),
    }, status=status)
