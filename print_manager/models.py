from django.db import models
from django.contrib.auth.models import User
from django.shortcuts import render
from django.contrib.auth.decorators import user_passes_test
from django.core.exceptions import ValidationError
from django.template.defaultfilters import filesizeformat

# Limites de upload
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = ['.stl', '.obj', '.3mf', '.amf']

def validate_file_size_and_extension(value):
    # 1. Validação de Tamanho
    if value.size > MAX_UPLOAD_SIZE:
        raise ValidationError(
            f'O arquivo excede o limite de {filesizeformat(MAX_UPLOAD_SIZE)}. Tamanho atual: {filesizeformat(value.size)}'
        )
        
    # 2. Validação de Extensão
    import os
    ext = os.path.splitext(value.name)[1]  # Pega a extensão
    if not ext.lower() in ALLOWED_EXTENSIONS:
        raise ValidationError(
            f'Tipo de arquivo não suportado. Extensões permitidas: {", ".join(ALLOWED_EXTENSIONS)}'
        )

class Project(models.Model):
    #  outros campos
    project_file = models.FileField(
        upload_to='project_files/', 
        validators=[validate_file_size_and_extension]
    )
    

# Função de teste para verificar se o usuário é is_staff
def is_coordinator(user):
    return user.is_authenticated and user.is_staff

@user_passes_test(is_coordinator, login_url='/login/') # Redireciona para /login/ se falhar
def coordinator_dashboard(request):
    # Lógica da dashboard (filtros, listagem de projetos)
    # ...
    return render(request, 'coordinator/dashboard.html', {})

class PrintRequest(models.Model):
    STATUS_CHOICES = [
        ('pending','Pendente'),
        ('approved','Aprovado'),
        ('rejected','Reprovado'),
        ('printing','Em Impressão'),
        ('finished','Finalizado'),
    ]

    name = models.CharField(max_length=120)
    email = models.EmailField()
    whatsapp = models.CharField(max_length=40, blank=True)
    turma = models.CharField(max_length=80, blank=True)
    justification = models.TextField(help_text='Justifique: por que, disciplina, projeto', blank=True)
    filament_color = models.CharField(max_length=50, blank=True)
    details = models.TextField(blank=True, help_text='Tamanho, etapas, observações')
    file = models.FileField(upload_to='uploads/')
    file_type = models.CharField(max_length=20, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    coordinator_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # detectar tipo de arquivo pela extensão
        if self.file and not self.file_type:
            name = self.file.name.lower()
            if name.endswith('.stl'):
                self.file_type = 'stl'
            elif name.endswith('.obj'):
                self.file_type = 'obj'
            else:
                self.file_type = 'other'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.created_at:%Y-%m-%d} - {self.status}"
