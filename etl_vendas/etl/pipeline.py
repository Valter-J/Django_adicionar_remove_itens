from decimal import Decimal

import pandas as pd
from django.db import transaction

from .models import Execucao, Venda

COLUNAS = ["pedido", "data", "produto", "categoria", "quantidade", "preco_unitario", "cidade"]


def extrair(arquivo):
    """E: lê o CSV do jeito que veio, tudo como texto."""
    return pd.read_csv(arquivo, sep=";", dtype=str, encoding="utf-8")


def transformar(df):
    """T: limpa, converte os tipos e calcula o total."""
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()

    faltando = set(COLUNAS) - set(df.columns)
    if faltando:
        raise ValueError(f"Colunas faltando no CSV: {', '.join(sorted(faltando))}")

    df["produto"] = df["produto"].str.strip().str.capitalize()
    df["categoria"] = df["categoria"].str.strip().str.capitalize()
    df["cidade"] = df["cidade"].str.strip().str.title()

    df["pedido"] = pd.to_numeric(df["pedido"], errors="coerce")
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y", errors="coerce")
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce")
    df["preco_unitario"] = pd.to_numeric(
        df["preco_unitario"].str.replace(",", ".", regex=False), errors="coerce"
    )

    df = df.dropna(subset=COLUNAS)                # tira linhas com campo vazio ou inválido
    df = df[df["quantidade"] > 0]                 # tira quantidade zero ou negativa
    df = df.drop_duplicates(subset="pedido")      # tira pedidos repetidos

    df["pedido"] = df["pedido"].astype(int)
    df["quantidade"] = df["quantidade"].astype(int)
    df["total"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    return df


def carregar(df):
    """L: grava no banco. Pedido que já existe é atualizado, não duplicado."""
    vendas = [
        Venda(
            pedido=linha.pedido,
            data=linha.data.date(),
            produto=linha.produto,
            categoria=linha.categoria,
            quantidade=linha.quantidade,
            preco_unitario=Decimal(str(linha.preco_unitario)),
            total=Decimal(str(linha.total)),
            cidade=linha.cidade,
        )
        for linha in df.itertuples(index=False)
    ]
    with transaction.atomic():
        Venda.objects.bulk_create(
            vendas,
            update_conflicts=True,
            unique_fields=["pedido"],
            update_fields=["data", "produto", "categoria", "quantidade",
                           "preco_unitario", "total", "cidade"],
        )
    return len(vendas)


def executar(arquivo, nome):
    """Roda o E, o T e o L em sequência e registra o resultado."""
    execucao = Execucao(arquivo=nome)
    try:
        bruto = extrair(arquivo)
        limpo = transformar(bruto)
        execucao.lidas = len(bruto)
        execucao.carregadas = carregar(limpo)
        execucao.descartadas = execucao.lidas - execucao.carregadas
        execucao.sucesso = True
        execucao.mensagem = "Concluída sem erros."
    except Exception as erro:
        execucao.mensagem = f"{type(erro).__name__}: {erro}"
    execucao.save()
    return execucao