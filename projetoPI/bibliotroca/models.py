from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings  
from django.contrib.auth.models import User


class Usuario(AbstractUser):
    nome_completo = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    foto = models.ImageField(
        upload_to='fotos_usuarios/',  
        blank=True,   
        null=True   )  
    
    
    def __str__(self):
        return self.nome_completo

 
class Livro(models.Model):
    nome = models.CharField(max_length=255)
    foto = models.ImageField(upload_to='livro/')
    genero = models.CharField(max_length=100)
    detalhes = models.TextField()  
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    autor = models.CharField(max_length=255, blank=True, null=True)
    paginas = models.IntegerField(blank=True, null=True)
    ano = models.CharField(max_length=10, blank=True, null=True)
    editora = models.CharField(max_length=255, blank=True, null=True)
    isbn = models.CharField(max_length=20, blank=True, null=True)
    def delete(self, *args, **kwargs):
        
        if self.foto:
            self.foto.delete(save=False)
        
       
        super().delete(*args, **kwargs)

    def __str__(self):
        return self.nome

class Mensagem(models.Model):
    livro = models.ForeignKey(Livro, on_delete=models.CASCADE, related_name='mensagens') # Adicionei um related_name para Livro
    usuario_remetente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mensagens_enviadas_publicas')
    usuario_destinatario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mensagens_recebidas_publicas')
    conteudo = models.TextField()
    data_envio = models.DateTimeField(auto_now_add=True)
    lida = models.BooleanField(default=False)

    def __str__(self):
        return f"De {self.usuario_remetente.username} para {self.usuario_destinatario.username} sobre {self.livro.nome}"

class MensagemPrivada(models.Model):
    remetente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mensagens_privadas_enviadas')
    destinatario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mensagens_privadas_recebidas')
    conteudo = models.TextField()
    lida = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return f'De {self.remetente.nome_completo} para {self.destinatario.nome_completo}'


   
    autor = models.CharField(max_length=255, blank=True, null=True)
    paginas = models.IntegerField(blank=True, null=True)
    ano = models.CharField(max_length=10, blank=True, null=True)
    editora = models.CharField(max_length=255, blank=True, null=True)
    isbn = models.CharField(max_length=20, blank=True, null=True)





class LivroVenda(models.Model):
    vendedor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    titulo = models.CharField(max_length=200)
    autor = models.CharField(max_length=200)
    preco = models.DecimalField(max_digits=8, decimal_places=2)
    foto = models.ImageField(upload_to="livros_venda/")
    descricao = models.TextField(blank=True)

    def __str__(self):
        return self.titulo


class Carrinho(models.Model):
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    def total(self):
        return sum(item.subtotal() for item in self.itens.all())


class ItemCarrinho(models.Model):
    carrinho = models.ForeignKey(Carrinho, related_name="itens", on_delete=models.CASCADE)
    livro = models.ForeignKey(LivroVenda, on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.livro.preco * self.quantidade


class Pedido(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    endereco = models.CharField(max_length=255)
    cidade = models.CharField(max_length=100)
    cep = models.CharField(max_length=20)
    pago = models.BooleanField(default=False)
    criado_em = models.DateTimeField(auto_now_add=True)

    def total(self):
        return sum(item.subtotal() for item in self.itens.all())


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, related_name="itens", on_delete=models.CASCADE)
    livro = models.ForeignKey(LivroVenda, on_delete=models.CASCADE)
    quantidade = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.livro.preco * self.quantidade
