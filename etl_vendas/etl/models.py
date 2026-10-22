from django.db import models


class Venda(models.Model):
    pedido = models.PositiveIntegerField(unique=True)
    data = models.DateField()
    produto = models.CharField(max_length=100)
    categoria = models.CharField(max_length=50)
    quantidade = models.PositiveIntegerField()
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    cidade = models.CharField(max_length=60)

    class Meta:
        ordering = ["-data", "pedido"]

    def __str__(self):
        return f"Pedido {self.pedido} - {self.produto}"


class Execucao(models.Model):
    iniciada_em = models.DateTimeField(auto_now_add=True)
    arquivo = models.CharField(max_length=255)
    lidas = models.PositiveIntegerField(default=0)
    carregadas = models.PositiveIntegerField(default=0)
    descartadas = models.PositiveIntegerField(default=0)
    sucesso = models.BooleanField(default=False)
    mensagem = models.TextField(blank=True)

    class Meta:
        ordering = ["-iniciada_em"]
        verbose_name = "execução"
        verbose_name_plural = "execuções"

    def __str__(self):
        return f"{self.iniciada_em:%d/%m/%Y %H:%M} - {self.arquivo}"