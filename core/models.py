from django.db import models
from django.contrib.auth.models import User


class Perfil(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="perfil")
    nome_completo = models.CharField(max_length=255, blank=True)
    nome_social = models.CharField(max_length=255, blank=True, null=True)
    telefone = models.CharField(max_length=20, blank=True)
    cpf_cnpj = models.CharField(max_length=20, blank=True)
    endereco = models.CharField(max_length=255, blank=True)
    foto = models.ImageField(upload_to="perfis/", blank=True, null=True)

    def __str__(self) -> str:
        return self.nome_completo or self.user.username


class Animal(models.Model):
    BRINCO_MAX = 32
    SEXO_CHOICES = [("F", "Fêmea"), ("M", "Macho")]

    brinco = models.CharField(max_length=BRINCO_MAX, unique=True)
    nome = models.CharField(max_length=100, blank=True)

    especie = models.CharField(max_length=50, blank=True)  # NOVO
    numero_identificacao = models.CharField(max_length=50, blank=True)  # NOVO

    data_nascimento = models.DateField(null=True, blank=True)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES, default="F")

    def __str__(self) -> str:
        return f"{self.brinco} - {self.nome or 'Sem nome'}"


class Vacina(models.Model):
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name="vacinas")
    nome = models.CharField(max_length=100)
    data_aplicacao = models.DateField()
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["-data_aplicacao"]

    def __str__(self) -> str:
        return f"{self.nome} ({self.data_aplicacao}) - {self.animal}"
