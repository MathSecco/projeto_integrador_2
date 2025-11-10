from django.contrib import admin
from .models import Animal, Vacina

@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ("brinco", "nome", "sexo", "data_nascimento")
    search_fields = ("brinco", "nome")

@admin.register(Vacina)
class VacinaAdmin(admin.ModelAdmin):
    list_display = ("nome", "animal", "data_aplicacao")
    search_fields = ("nome", "animal__brinco")
    list_filter = ("nome",)
