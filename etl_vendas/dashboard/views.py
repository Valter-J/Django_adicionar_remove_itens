from django.db.models import Avg, Count, Q, Sum
from django.shortcuts import render

from etl.models import Execucao, Venda


def painel(request):
    vendas = Venda.objects.aggregate(
        faturamento=Sum("total"), pedidos=Count("id"), ticket_medio=Avg("total"),
    )
    execucoes = Execucao.objects.aggregate(
        total=Count("id"),
        falhas=Count("id", filter=Q(sucesso=False)),
        lidas=Sum("lidas"),
        carregadas=Sum("carregadas"),
        descartadas=Sum("descartadas"),
    )
    lidas = execucoes["lidas"] or 0
    carregadas = execucoes["carregadas"] or 0
    execucoes["aproveitamento"] = round(100 * carregadas / lidas, 1) if lidas else 0

    por_categoria = (Venda.objects.values("categoria")
                     .annotate(faturamento=Sum("total"))
                     .order_by("-faturamento"))
    ultimas = list(Execucao.objects.all()[:10])
    em_ordem = ultimas[::-1]  # do mais antigo para o mais novo, para o gráfico

    graficos = {
        "categorias": {
            "rotulos": [linha["categoria"] for linha in por_categoria],
            "valores": [float(linha["faturamento"]) for linha in por_categoria],
        },
        "execucoes": {
            "rotulos": [f"{e.iniciada_em:%d/%m %H:%M}" for e in em_ordem],
            "carregadas": [e.carregadas for e in em_ordem],
            "descartadas": [e.descartadas for e in em_ordem],
        },
    }

    contexto = {
        "vendas": vendas,
        "execucoes": execucoes,
        "ultimas": ultimas,
        "graficos": graficos,
    }
    return render(request, "dashboard/painel.html", contexto)