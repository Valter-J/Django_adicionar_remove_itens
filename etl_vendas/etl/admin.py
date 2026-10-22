from django.contrib import admin

from .models import Execucao, Venda


@admin.register(Venda)
class VendaAdmin(admin.ModelAdmin):
    list_display = ["pedido", "data", "produto", "categoria", "quantidade", "total", "cidade"]
    list_filter = ["categoria", "cidade"]
    search_fields = ["produto"]


@admin.register(Execucao)
class ExecucaoAdmin(admin.ModelAdmin):
    list_display = ["iniciada_em", "arquivo", "lidas", "carregadas", "descartadas", "sucesso"]