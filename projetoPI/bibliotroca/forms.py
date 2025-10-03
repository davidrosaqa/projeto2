from django import forms
from .models import Livro
from .models import Usuario
from django.contrib.auth.forms import PasswordChangeForm
from .models import LivroVenda
GENERO_CHOICES = [
    ('', 'Selecione o Gênero'),
    ('Ficcao', 'Ficção'),
    ('Romance', 'Romance'),
    ('Suspense', 'Suspense'),
    ('Terror', 'Terror'),
    ('Fantasia', 'Fantasia'),
    ('Ciencia Ficcao', 'Ciência Ficção'),
    ('Biografia', 'Biografia'),
    ('Autoajuda', 'Autoajuda'),
    ('Outros', 'Outros'),
]

class LivroForm(forms.ModelForm):
    genero = forms.ChoiceField(label='Gênero', choices=GENERO_CHOICES)

    class Meta:
        model = Livro
        fields = [
            'nome',
            'foto',
            'genero',
            'autor',
            'paginas',
            'ano',
            'editora',
            'isbn',
            'detalhes',  
        ]

class PerfilForm(forms.ModelForm):
    class Meta:
        model = Usuario
        fields = ['email', 'foto']

class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label="Senha Atual",
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    new_password1 = forms.CharField(
        label="Nova Senha",
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )
    new_password2 = forms.CharField(
        label="Confirme a Nova Senha",
        widget=forms.PasswordInput(attrs={'class': 'form-control'})
    )

class EnviarMensagemForm(forms.Form):
    destinatario = forms.CharField(label='Para:(nome completo)')
    conteudo = forms.CharField(widget=forms.Textarea, label='Mensagem:')


class ResponderMensagemForm(forms.Form):
    conteudo = forms.CharField(widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Digite sua resposta'}))




    from .models import LivroVenda

class LivroVendaForm(forms.ModelForm):
    class Meta:
        model = LivroVenda
        fields = ["titulo", "autor", "preco", "foto", "descricao"]