from datetime import date, timedelta
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from .models import Animal, Vacina

def dashboard(request: HttpRequest) -> HttpResponse:
    total_animais = Animal.objects.count()
    total_vacinas = Vacina.objects.count()

    # Alerta simplificado: “pendente” se o animal não tem nenhuma vacina nos últimos 180 dias
    cutoff = date.today() - timedelta(days=180)
    animais_pendentes = (
        Animal.objects.exclude(vacinas__data_aplicacao__gt=cutoff)
        .distinct()
        .order_by("brinco")[:10]
    )

    kpis = {
        "total_animais": total_animais,
        "total_vacinas": total_vacinas,
        "pendentes": animais_pendentes,
    }
    return render(request, "dashboard.html", {"kpis": kpis})

def animal_list(request: HttpRequest) -> HttpResponse:
    animais = Animal.objects.order_by("brinco")
    return render(request, "animal_list.html", {"animais": animais})

def animal_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        brinco = request.POST.get("brinco") or ""
        nome = request.POST.get("nome") or ""
        sexo = request.POST.get("sexo") or "F"
        data_nasc = request.POST.get("data_nascimento") or None
        animal = Animal.objects.create(
            brinco=brinco, nome=nome, sexo=sexo, data_nascimento=data_nasc or None
        )
        return redirect("animal_detail", pk=animal.pk)
    return render(request, "animal_form.html")

def animal_detail(request: HttpRequest, pk: int) -> HttpResponse:
    animal = get_object_or_404(Animal, pk=pk)
    return render(request, "animal_detail.html", {"animal": animal})

def vacina_create(request: HttpRequest, animal_id: int) -> HttpResponse:
    animal = get_object_or_404(Animal, pk=animal_id)
    if request.method == "POST":
        Vacina.objects.create(
            animal=animal,
            nome=request.POST.get("nome") or "Vacina",
            data_aplicacao=request.POST.get("data_aplicacao") or date.today(),
            observacoes=request.POST.get("observacoes") or "",
        )
        return redirect("animal_detail", pk=animal.pk)
    return render(request, "vacina_form.html", {"animal": animal})

def relatorios(request: HttpRequest) -> HttpResponse:
    # Relatório simples: últimos 30 dias e top 5 vacinas
    trinta = date.today() - timedelta(days=30)
    ultimas = Vacina.objects.filter(data_aplicacao__gte=trinta)[:20]
    # “Top vacinas” simplificado por nome
    top = (
        Vacina.objects.values("nome")
        .order_by()
        .distinct()[:5]
    )
    return render(request, "relatorios.html", {"ultimas": ultimas, "top": top})
