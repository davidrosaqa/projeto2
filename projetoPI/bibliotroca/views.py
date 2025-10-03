from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Livro, Mensagem, Usuario,MensagemPrivada
from .forms import LivroForm
from .forms import EnviarMensagemForm
from django.db import models
from .forms import ResponderMensagemForm
from django.contrib.auth import get_user_model
Usuario = get_user_model()
import requests
from django.http import JsonResponse
from django.contrib.auth import update_session_auth_hash
from .forms import PerfilForm, CustomPasswordChangeForm
import os
import json
import google.generativeai as genai
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages

def home(request):
    return render(request, 'home.html')

def cadastrar(request):
    if request.method == "POST":
        nome = request.POST["nome"]
        email = request.POST["email"]
        senha = request.POST["senha"]
        confirmar_senha = request.POST.get("confirmar_senha", "")

        if senha != confirmar_senha:
            return render(request, "cadastro.html", {
                "error": "As senhas não coincidem!",
                "nome": nome,
                "email": email
            })

        if Usuario.objects.filter(email=email).exists():
            return render(request, "cadastro.html", {"error": "E-mail já cadastrado"})

        try:
            usuario = Usuario.objects.create_user(
                username=email,
                email=email,
                password=senha,
                nome_completo=nome
            )
            messages.success(request, "Usuário cadastrado com sucesso!")
            return redirect("logar")
        except Exception as e:
            print(f"Erro ao cadastrar usuário: {e}")
            return render(request, "cadastro.html", {"error": "Erro ao cadastrar usuário. Tente novamente."})

    return render(request, "cadastro.html")

@login_required
def excluir_perfil(request):
    user = request.user
    user.delete() 
    logout(request)  
    return redirect("home")  

def logar(request):
    if request.method == "POST":
        email = request.POST["email"]
        senha = request.POST["senha"]

        user = authenticate(request, username=email, password=senha)
        if user is not None:
            login(request, user)
            return redirect("home")
        else:
            return render(request, "registration/login.html", {"error": "E-mail ou senha inválidos"})

    return render(request, "registration/login.html")



def sair(request):
    logout(request)
    return redirect("logar")

@login_required
def cadastrar_livro(request):
    if request.method == 'POST':
        form = LivroForm(request.POST, request.FILES)
        if form.is_valid():
            livro = form.save(commit=False)
            livro.usuario = request.user
            livro.save()
            messages.success(request,"Livro cadastrado com sucesso!")
            return redirect('livros')
    else:
        form = LivroForm()
    return render(request, 'cadastrar_livro.html', {'form': form})


def livros(request):
    
        generos = Livro.objects.values_list('genero', flat=True).distinct()  
        genero_selecionado = request.GET.get('genero')

        if genero_selecionado:
            livros = Livro.objects.filter(genero=genero_selecionado).order_by('nome')
        else:
            livros = Livro.objects.all().order_by('nome')

        messages_to_display = list(messages.get_messages(request))
        print(f"Número de mensagens na sessão ao carregar livros: {len(messages_to_display)}")
        return render(request, 'livros.html', {'livros': livros, 'generos': generos, 'genero_selecionado': genero_selecionado, 'messages_to_display': messages_to_display})

@login_required
def enviar_mensagem_publica(request, livro_id):
    livro = get_object_or_404(Livro, pk=livro_id)
    if request.method == 'POST':
        if request.user.is_authenticated:
            conteudo = request.POST.get('mensagem')
            if conteudo:
                Mensagem.objects.create(
                    livro=livro,
                    usuario_remetente=request.user,
                    usuario_destinatario=livro.usuario, 
                    conteudo=conteudo
                )
                return redirect('detalhes_livro', livro_id=livro_id)
            else:
                messages.warning(request, "A mensagem não pode estar vazia.")
        else:
            messages.warning(request, "Efetue o login para enviar mensagens.")
    return redirect('detalhes_livro', livro_id=livro_id)



@login_required
def mensagens_recebidas(request):
    mensagens = MensagemPrivada.objects.filter(destinatario=request.user).order_by('-criado_em')
    form = EnviarMensagemForm()

    if request.method == 'POST':
        form = EnviarMensagemForm(request.POST)
        if form.is_valid():
            remetente_id = request.POST.get('remetente_id')
            if remetente_id:
                try:
                    remetente = Usuario.objects.get(pk=remetente_id)
                    if remetente == request.user:
                        messages.warning(request, "Você não pode enviar mensagens para si mesmo.")
                    else:
                        MensagemPrivada.objects.create(
                            remetente=request.user,
                            destinatario=remetente,
                            conteudo=form.cleaned_data['conteudo']
                        )
                        messages.success(request, f"Resposta para {remetente.nome_completo} enviada com sucesso!")
                        form = EnviarMensagemForm()
                except Usuario.DoesNotExist:
                    messages.error(request, "Usuário remetente não encontrado.")
                except Exception as e:
                    messages.error(request, f"Erro ao enviar resposta: {e}")
            else:
                messages.error(request, "ID do remetente não fornecido.")
        

    context = {
        'mensagens': mensagens,
        'form': form,
    }
    return render(request, 'mensagens_recebidas.html', context)

@login_required
def excluir_mensagem(request, pk):
    mensagem = get_object_or_404(MensagemPrivada, pk=pk, destinatario=request.user)
    if request.method == 'POST':  
        mensagem.delete()
        messages.success(request, "Mensagem excluída com sucesso!")
        return redirect('mensagens_recebidas')
    
    elif request.method == 'GET':
        mensagem.delete()
        messages.success(request, "Mensagem excluída com sucesso!")
        return redirect('mensagens_recebidas')
    
@login_required
def enviar_mensagem_privada(request, pk):
    livro = get_object_or_404(Livro, pk=pk)
    if request.method == 'POST':
        form = EnviarMensagemForm(request.POST)
        if form.is_valid():
            destinatario_nome_completo = form.cleaned_data.get('destinatario')
            
            if destinatario_nome_completo:
                try:
                    destinatario = Usuario.objects.get(nome_completo=destinatario_nome_completo)
                   
                    if request.user == destinatario:
                        messages.warning(request, "Você não pode enviar mensagens para si mesmo.")
                    elif request.user != livro.usuario:
                        MensagemPrivada.objects.create(
                            remetente=request.user,
                            destinatario=destinatario,
                            conteudo=form.cleaned_data['conteudo']
                        )
                        messages.success(request, "Mensagem privada enviada com sucesso!")
                        return redirect('detalhes_livro', livro_id=pk)
                except Usuario.DoesNotExist:
                    messages.error(request, f"Usuário '{destinatario_nome_completo}' não encontrado.")
            else:
                messages.error(request, "Por favor, especifique um destinatário.")
        else:
            messages.error(request, "Erro ao enviar mensagem privada. Verifique o formulário.")
    else:
        form = EnviarMensagemForm()
    return render(request, 'detalhes_livro.html', {'livro': livro, 'form': form})



@login_required
def home(request):
    livros = Livro.objects.all()
    if request.user.is_authenticated:
        mensagens_nao_lidas = MensagemPrivada.objects.filter(
            destinatario=request.user,
            lida=False
        ).count()
    else:
        mensagens_nao_lidas = 0
    return render(request, 'home.html', {'livros': livros, 'mensagens_nao_lidas': mensagens_nao_lidas})

@login_required
def responder_mensagem(request, remetente_id):
    remetente = get_object_or_404(Usuario, pk=remetente_id)
    if request.method == 'POST':
        form = EnviarMensagemForm(request.POST)
        if form.is_valid():
            MensagemPrivada.objects.create(
                remetente=request.user,
                destinatario=remetente,
                conteudo=form.cleaned_data['conteudo']
            )
            messages.success(request, f"Resposta para {remetente.nome_completo} enviada com sucesso!")
            return redirect('mensagens_recebidas') # Ou para outra página relevante
        else:
            messages.error(request, "Erro ao enviar resposta.")
    else:
        form = EnviarMensagemForm()
    return render(request, 'responder_mensagem.html', {'form': form, 'remetente': remetente})




@login_required

def detalhes_livro(request, livro_id):
    livro = get_object_or_404(Livro, pk=livro_id)
    mensagens_publicas = Mensagem.objects.filter(livro=livro).order_by('data_envio')
    mensagens_privadas = MensagemPrivada.objects.filter(
        models.Q(remetente=request.user, destinatario=livro.usuario) |
        models.Q(remetente=livro.usuario, destinatario=request.user)
    ).order_by("id")
    form = EnviarMensagemForm() 

    if request.user and livro.usuario:
        novas_mensagens = Mensagem.objects.filter(livro=livro, usuario_destinatario=request.user, lida=False)

    if request.method == 'POST':
        form = EnviarMensagemForm(request.POST)
        if form.is_valid():
            destinatario_nome_completo = request.POST.get('destinatario') 
            if destinatario_nome_completo:
                try:
                    destinatario = Usuario.objects.get(nome_completo=destinatario_nome_completo)
                    if request.user == destinatario:
                        messages.warning(request, "Você não pode enviar mensagens para si mesmo.")
                    else:
                        MensagemPrivada.objects.create(
                            remetente=request.user,
                            destinatario=destinatario,
                            conteudo=form.cleaned_data['mensagem'], 
                            livro=livro
                        )
                        messages.success(request, "Mensagem privada enviada com sucesso!")
                        return redirect('detalhes_livro', livro_id=livro.id) 
                except Usuario.DoesNotExist:
                    messages.error(request, f"Usuário com o nome '{destinatario_nome_completo}' não encontrado.")
                except Exception as e:
                    messages.error(request, f"Erro ao enviar resposta: {e}")
            else:
                messages.error(request, "Por favor, especifique um destinatário.")
        else:
            messages.error(request, "Erro ao enviar mensagem privada. Verifique o formulário.")

    context = {
        'livro': livro,
        'mensagens_publicas': mensagens_publicas,
        'mensagens_privadas': mensagens_privadas,
        'novas_mensagens': novas_mensagens if 'novas_mensagens' in locals() else None,
        'form': form, # Passe o formulário para o contexto
    }
    return render(request, 'detalhes_livro.html', context)

@login_required
def excluir_livro(request, livro_id):
    livro = get_object_or_404(Livro, pk=livro_id)
    if livro.usuario == request.user:
        livro.delete()
        messages.success(request, "Livro excluído com sucesso!")
        return redirect('livros')
    else:
        messages.error(request, "Você não tem permissão para excluir este livro.")
        return redirect('livros')

def home(request):
    livros = Livro.objects.all()
    if request.user.is_authenticated:
        mensagens_nao_lidas = MensagemPrivada.objects.filter(
            destinatario=request.user,
            lida=False
        ).count()
    else:
        mensagens_nao_lidas = 0
    return render(request, 'home.html', {'livros': livros, 'mensagens_nao_lidas': mensagens_nao_lidas})




def buscar_livro(request):
    titulo_pt = request.GET.get("titulo")
    if not titulo_pt:
        return JsonResponse({"sucesso": False, "erro": "Nenhum título informado"})

    
    url_google_books = f"https://www.googleapis.com/books/v1/volumes?q=intitle:{titulo_pt}&maxResults=1"
    
    try:
        response = requests.get(url_google_books, timeout=10)
        response.raise_for_status()
    except requests.exceptions.Timeout:
        return JsonResponse({"sucesso": False, "erro": "Tempo limite excedido ao buscar livro (Google Books)."})
    except requests.exceptions.RequestException as e:
        return JsonResponse({"sucesso": False, "erro": f"Erro ao acessar API do Google Books: {e}"})

    data = response.json()

    
    if not data.get("items"):
        return JsonResponse({"sucesso": False, "erro": "Livro não encontrado no Google Books."})

    livro_google_data = data["items"][0]["volumeInfo"] 

   
    
    autores_list = livro_google_data.get("authors", [])
    editoras_list = livro_google_data.get("publisher", [])
    
  

    resultado = {
        "sucesso": True,
        "autor": autores_list[0] if autores_list else "",
        "paginas": livro_google_data.get("pageCount", ""), 
        "ano": livro_google_data.get("publishedDate", "")[:4], 
        "editora": editoras_list[0] if editoras_list else "",
        "isbn": "", 
    }

 
    industry_identifiers = livro_google_data.get("industryIdentifiers", [])
    for identifier in industry_identifiers:
        if identifier.get("type") == "ISBN_13":
            resultado["isbn"] = identifier.get("identifier", "")
            break 
        elif identifier.get("type") == "ISBN_10":
            resultado["isbn"] = identifier.get("identifier", "") 

    
    if not resultado["autor"]: resultado["autor"] = ""
    if not resultado["paginas"]: resultado["paginas"] = ""
    if not resultado["ano"]: resultado["ano"] = ""
    if not resultado["editora"]: resultado["editora"] = ""
    if not resultado["isbn"]: resultado["isbn"] = ""

    return JsonResponse(resultado)


def contatos(request):
    return render(request, "contatos.html")


@login_required
def perfil(request):
    if request.method == "POST":
        form = PerfilForm(request.POST, request.FILES, instance=request.user)
        senha_form = CustomPasswordChangeForm(user=request.user, data=request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Perfil atualizado com sucesso!")
            return redirect("perfil.html")

        if senha_form.is_valid():
            user = senha_form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Senha alterada com sucesso!")
            return redirect("perfil.html")
    else:
        form = PerfilForm(instance=request.user)
        senha_form = CustomPasswordChangeForm(user=request.user)

    return render(request, "perfil.html", {"form": form, "senha_form": senha_form})


@login_required
def alterar_foto(request):
    if request.method == "POST":
        foto = request.FILES.get("foto")
        if foto:
            request.user.foto = foto
            request.user.save()
            messages.success(request, "Foto de perfil alterada com sucesso!")
    return redirect('perfil')

@login_required
def alterar_email(request):
    if request.method == "POST":
        novo_email = request.POST.get("email")
        if novo_email:
            request.user.email = novo_email
            request.user.username = novo_email   # <-- aqui garante login pelo novo email
            request.user.save()
            messages.success(request, "Email alterado com sucesso!")
    return redirect("perfil")

@login_required
def alterar_senha(request):
    if request.method == "POST":
        senha_atual = request.POST.get("senha_atual")
        nova_senha = request.POST.get("nova_senha")
        confirmar = request.POST.get("confirmar_senha")

        if request.user.check_password(senha_atual) and nova_senha == confirmar:
            request.user.set_password(nova_senha)
            request.user.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, "Senha alterada com sucesso!")
        else:
            messages.error(request, "Erro ao alterar a senha.")
    return redirect('perfil')








        








genai.configure(api_key="AIzaSyB2HHYG8g6v9KwGM-qhCNZ2dJCyg9zfCDE")


@csrf_exempt   
def chat(request):
    if request.method == "GET":
        
        return render(request, "chat.html")

    elif request.method == "POST":
        try:
            body = json.loads(request.body.decode("utf-8"))
            messages = body.get("messages", [])

            if not messages:
                return JsonResponse({"error": "messages empty"}, status=400)

            
            model = genai.GenerativeModel("gemini-1.5-flash")

           
            user_input = messages[-1]["content"]

            
            resp = model.generate_content(user_input)

            return JsonResponse({"reply": resp.text})

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    else:
        return JsonResponse({"error": "Método não permitido"}, status=405)