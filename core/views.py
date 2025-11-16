from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PerfilForm, RegistroForm
from .models import Animal, Vacina, Perfil


def home(request: HttpRequest) -> HttpResponse:
    return render(request, "home.html")


@login_required
def dashboard(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        nome = request.POST.get("nome") or ""
        especie = request.POST.get("especie") or ""
        numero_identificacao = request.POST.get("numero_identificacao") or ""
        data_nascimento_str = request.POST.get("data_nascimento") or ""

        data_nascimento = None
        if data_nascimento_str:
            try:
                data_nascimento = date.fromisoformat(data_nascimento_str)
            except ValueError:
                data_nascimento = None

        animal = Animal.objects.create(
            brinco=numero_identificacao or nome or "SEM-BRINCO",
            nome=nome,
            especie=especie,
            numero_identificacao=numero_identificacao,
            data_nascimento=data_nascimento,
        )
        messages.success(request, "Animal cadastrado com sucesso!")
        return redirect("animal_detail", pk=animal.pk)

    total_animais = Animal.objects.count()
    total_vacinas = Vacina.objects.count()

    cutoff = date.today() - timedelta(days=180)
    animais_pendentes = (
        Animal.objects.exclude(vacinas__data_aplicacao__gt=cutoff)
        .distinct()
        .order_by("brinco")[:10]
    )

    historico = Vacina.objects.select_related("animal").order_by("-data_aplicacao")[:5]

    context = {
        "total_animais": total_animais,
        "total_vacinas": total_vacinas,
        "animais_pendentes": animais_pendentes,
        "historico": historico,
    }
    return render(request, "dashboard.html", context)


def login_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("dashboard")
        messages.error(request, "Usuário ou senha inválidos.")
    else:
        form = AuthenticationForm()
    return render(request, "usuario/login.html", {"form": form})


def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    return redirect("home")


def registro_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Conta criada com sucesso!")
            return redirect("login")
        messages.error(request, "Erro ao criar a conta. Verifique os dados.")
    else:
        form = RegistroForm()
    return render(request, "usuario/registro.html", {"form": form})


@login_required
def perfil_view(request: HttpRequest) -> HttpResponse:
    usuario = request.user
    total_animais = Animal.objects.count()
    total_vacinas = Vacina.objects.count()

    context = {
        "usuario": usuario,
        "total_animais": total_animais,
        "total_vacinas": total_vacinas,
    }
    return render(request, "usuario/perfil.html", context)


@login_required
def editar_perfil_view(request: HttpRequest) -> HttpResponse:
    user = request.user
    if not hasattr(user, "perfil"):
        Perfil.objects.create(user=user)

    if request.method == "POST":
        form = PerfilForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Perfil atualizado com sucesso!")
            return redirect("perfil")
    else:
        form = PerfilForm(instance=user)

    return render(request, "usuario/editar_perfil.html", {"form": form})


@login_required
def animal_list(request: HttpRequest) -> HttpResponse:
    animais = Animal.objects.order_by("brinco")
    return render(request, "animal_list.html", {"animais": animais})


@login_required
def animal_create(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        brinco = request.POST.get("brinco") or ""
        nome = request.POST.get("nome") or ""
        sexo = request.POST.get("sexo") or "F"
        especie = request.POST.get("especie") or ""
        numero_identificacao = request.POST.get("numero_identificacao") or ""
        data_nasc = request.POST.get("data_nascimento") or None

        animal = Animal.objects.create(
            brinco=brinco or numero_identificacao or nome or "SEM-BRINCO",
            nome=nome,
            sexo=sexo,
            especie=especie,
            numero_identificacao=numero_identificacao,
            data_nascimento=data_nasc or None,
        )
        return redirect("animal_detail", pk=animal.pk)
    return render(request, "animal_form.html")


@login_required
def animal_detail(request: HttpRequest, pk: int) -> HttpResponse:
    animal = get_object_or_404(Animal, pk=pk)
    return render(request, "animal_detail.html", {"animal": animal})


@login_required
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


@login_required
def relatorios(request: HttpRequest) -> HttpResponse:
    data_inicio_str = request.GET.get("data_inicio") or ""
    data_fim_str = request.GET.get("data_fim") or ""

    qs = Vacina.objects.select_related("animal").all()

    try:
        if data_inicio_str:
            data_inicio = date.fromisoformat(data_inicio_str)
            qs = qs.filter(data_aplicacao__gte=data_inicio)
        if data_fim_str:
            data_fim = date.fromisoformat(data_fim_str)
            qs = qs.filter(data_aplicacao__lte=data_fim)
    except ValueError:
        messages.error(request, "Datas em formato inválido. Use o seletor de datas.")

    registros = qs.order_by("-data_aplicacao")[:100]

    context = {
        "registros": registros,
        "data_inicio": data_inicio_str,
        "data_fim": data_fim_str,
    }
    return render(request, "relatorios.html", context)
