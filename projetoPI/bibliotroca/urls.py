from django.urls import path
from . import views
from bibliotroca.views import cadastrar_livro
from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path('', views.home, name='home'),
    path('cadastrar/', views.cadastrar, name='cadastrar'),
    path('logar/', views.logar, name='logar'),
    path('sair/', views.sair, name='sair'),
    path('cadastrar_livro/', views.cadastrar_livro, name='cadastrar_livro'),
    path('livros/', views.livros, name='livros'),
    path('livros/<int:livro_id>/', views.detalhes_livro, name='detalhes_livro'),
    path('livros/<int:livro_id>/excluir/', views.excluir_livro, name='excluir_livro'),
    path('livros/<int:livro_id>/enviar-mensagem-publica/', views.enviar_mensagem_publica, name='enviar_mensagem_publica'),
    path('livros/<int:pk>/enviar-mensagem/', views.enviar_mensagem_privada, name='enviar_mensagem_privada'),
    path('mensagens/', views.mensagens_recebidas, name='mensagens_recebidas'),
    path('responder/<int:remetente_id>/', views.responder_mensagem, name='responder_mensagem'),
    path('mensagens/', views.mensagens_recebidas, name='mensagens_recebidas'),
    path('mensagens/responder/<int:remetente_id>/', views.responder_mensagem, name='responder_mensagem'),
    path('mensagens/excluir/<int:pk>/', views.excluir_mensagem, name='excluir_mensagem'),
    path('admin/', admin.site.urls),
    path("excluir-perfil/", views.excluir_perfil, name="excluir_perfil"),
    path("api/buscar-livro/", views.buscar_livro, name="buscar_livro_api"),
    path("contatos/", views.contatos, name="contatos"),
    path("perfil/", views.perfil, name="perfil"),
    path('perfil/alterar-foto/', views.alterar_foto, name='alterar_foto'),
    path('perfil/alterar-email/', views.alterar_email, name='alterar_email'),
    path('perfil/alterar-senha/', views.alterar_senha, name='alterar_senha'),
    
     
     
     path("chat/", views.chat, name="chat"),
    path('sair/', views.sair, name='sair')

]