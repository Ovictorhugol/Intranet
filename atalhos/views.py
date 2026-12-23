from collections import Counter
from datetime import timedelta
from hashlib import sha256
from pathlib import Path

from django.db import transaction
from django.http import Http404, HttpResponse, HttpResponseForbidden
from django.middleware.csrf import rotate_token
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_safe

from portal.models import ConviteLocal
from .forms import LinkForm, ICONES
from .models import Link, Registro

ASSETS = Path(__file__).parent / "assets"


@require_safe
def icone(request, nome):
    if nome not in ICONES or not nome:
        raise Http404
    return HttpResponse((ASSETS / "logos" / f"{nome}.png").read_bytes(), content_type="image/png")


@require_safe
def estilo(request):
    return HttpResponse((ASSETS / "catalogo.css").read_bytes(), content_type="text/css; charset=utf-8")


@require_safe
def script(request):
    return HttpResponse((ASSETS / "catalogo.js").read_bytes(), content_type="text/javascript; charset=utf-8")


@require_safe
def catalogo(request):
    ti = request.session.get("ti") is True
    itens = Link.visiveis(ti)
    return render(request, "catalogo.html", {"ti": ti, "request_links": True, "itens": itens,
                  "categorias": sorted(Counter(i["categoria"] for i in itens).items())})


@sensitive_post_parameters("codigo")
@require_http_methods(["GET", "POST"])
def entrar(request):
    if request.session.get("ti") is True:
        return redirect("ti_links")
    if request.method == "POST":
        resumo = sha256(request.POST.get("codigo", "").strip().encode()).hexdigest()
        if ConviteLocal.objects.filter(pk=2, resumo=resumo, validade__gt=timezone.now()).delete()[0]:
            request.session.flush()
            request.session["ti"] = True
            request.session.set_expiry(timezone.now() + timedelta(minutes=15))
            rotate_token(request)
            return redirect("ti_links")
        return render(request, "acesso_ti.html", {"erro": True}, status=403)
    return render(request, "acesso_ti.html")


@require_http_methods(["GET", "POST"])
@transaction.atomic
def painel(request):
    if request.session.get("ti") is not True:
        if request.method == "POST":
            return HttpResponseForbidden("Sessão da TI necessária.")
        return redirect("ti_entrar")
    chave = request.GET.get("editar")
    link = None
    if chave and chave != "novo":
        if not chave.isascii() or not chave.isdigit() or len(chave) > 18:
            raise Http404
        link = get_object_or_404(Link, pk=int(chave))
    status = 200
    form = None
    if chave:
        versao = link.versao if link else 0
        form = LinkForm(request.POST if request.method == "POST" else None, instance=link,
                        initial={"versao": versao})
    if request.method == "POST":
        acao = request.POST.get("acao")
        if not chave or acao not in ("publicar","salvar","arquivar") or (not link and acao=="arquivar"):
            return HttpResponse(status=400)
        if request.POST.get("versao") != str(versao):
            return render(request, "painel_links.html", {"ti":True, "conflito":True}, status=409)
        if acao == "arquivar" or form.is_valid():
            if acao == "arquivar":
                link.arquivado, link.pendente, link.publicado = True, False, None
                evento = "Arquivado"
            else:
                link = form.save(commit=False)
                if acao == "publicar":
                    link.publicar()
                    evento = "Publicado"
                else:
                    link.arquivado, link.pendente = False, True
                    evento = "Rascunho salvo"
            link.versao = versao + 1
            link.save()
            Registro.objects.create(link=link, versao=link.versao, nome=link.nome, acao=evento)
            request.session["resultado_ti"] = f"{evento} · {link.nome}"
            return redirect("ti_links")
        status = 400
    itens = list(Link.objects.order_by("arquivado", "nome"))
    return render(request, "painel_links.html", {
        "ti": True, "itens": itens, "form": form, "link": link, "icones": ICONES,
        "categorias": sorted({i.categoria for i in itens}),
        "historico": Registro.objects.order_by("-pk")[:10],
        "resultado": request.session.pop("resultado_ti", None),
    }, status=status)
