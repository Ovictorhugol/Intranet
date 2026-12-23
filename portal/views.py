from unicodedata import normalize, combining

from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_safe

from .models import Aviso, Selecao


def local_only(get_response):
    def middleware(request):
        request.get_host()
        if request.META.get("REMOTE_ADDR") not in {"127.0.0.1", "::1"}:
            return HttpResponse(status=403)
        edicao = request.path_info in {"/editor/", "/editor/entrar/", "/editor/sair/"}
        if getattr(settings, "PREVIA_LINKS", False) and request.path_info in {"/ti/links/", "/ti/entrar/"}:
            edicao = True
        if request.method not in ("GET", "HEAD") and not (edicao and request.method == "POST"):
            return HttpResponse(status=405, headers={"Allow": "GET, HEAD"})
        response = get_response(request)
        response["Content-Security-Policy"] = (
            "default-src 'none'; style-src 'self'; script-src 'self'; img-src 'self'; "
            "base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
        )
        response["Cache-Control"] = "no-store"
        return response
    return middleware


def chave(texto):
    return "".join(c for c in normalize("NFD", texto.casefold()) if not combining(c))


@require_safe
def mural(request, api=False):
    termo = request.GET.get("q", "").strip()[:100]
    categoria = request.GET.get("tipo", "")
    avisos = Aviso.mural()
    if categoria in Aviso.Categoria.values:
        avisos = avisos.filter(categoria=categoria)
    else:
        categoria = ""
    # Busca em memória restrita à pequena massa fictícia local.
    if termo:
        busca = chave(termo)
        avisos = [a for a in avisos if busca in chave(f"{a.titulo} {a.texto} {a.setor}")]
    if api:
        return JsonResponse({"avisos": [
            {"id": a.pk, "titulo": a.titulo, "texto": a.texto, "setor": a.setor,
             "categoria": a.categoria, "inicio": a.inicio} for a in avisos
        ]})
    destaques = [] if termo or categoria else Selecao.resolver(avisos, Selecao.atual())
    extras = {}
    if getattr(settings, "PREVIA_LINKS", False):
        from atalhos.models import Link
        links = Link.visiveis(request.session.get("ti") is True)
        extras = {"previa": True, "rapidos": [item for item in links if item["rapido"]]}
    return render(request, "mural.html", {
        **extras, "destaques": destaques, "avisos": avisos, "tipos": Aviso.Categoria.choices, "tipo": categoria, "q": termo
    })


@require_safe
def detalhe(request, pk):
    return render(request, "mural.html", {"aviso": get_object_or_404(Aviso.mural(), pk=pk)})


@require_safe
def estilo(request):
    return HttpResponse((settings.ROOT / "assets" / "portal.css").read_bytes(), content_type="text/css; charset=utf-8")


@require_safe
def carrossel(request):
    return HttpResponse((settings.ROOT / "assets" / "carrossel.js").read_bytes(),
                        content_type="text/javascript; charset=utf-8")
