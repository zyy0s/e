
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .forms import PrintRequestForm
from .models import PrintRequest
import urllib.parse

# página inicial
def index(request):
    return render(request,'index.html')

# formulário público
def submit_request(request):
    if request.method == 'POST':
        form = PrintRequestForm(request.POST, request.FILES)
        if form.is_valid():
            pr = form.save()
            # enviar e-mail/whatsapp de confirmação (opcional)
            # abrir modal é feito no template via javascript
            return redirect('print_manager:thankyou')
    else:
        form = PrintRequestForm()
    return render(request,'submit.html',{'form':form})

def thankyou(request):
    return render(request,'modal_submission.html')

# login simples para coordenador (usa auth do Django)
def coordinator_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            login(request,user)
            return redirect('print_manager:coordinator_dashboard')
        else:
            messages.error(request,'Credenciais inválidas ou sem permissão.')
    return render(request,'coordinator/login.html')

@login_required
def coordinator_dashboard(request):
    qs = PrintRequest.objects.all().order_by('-created_at')
    # filtros
    status = request.GET.get('status')
    q = request.GET.get('q')
    if status:
        qs = qs.filter(status=status)
    if q:
        qs = qs.filter(name__icontains=q) | qs.filter(email__icontains=q)
    return render(request,'coordinator/dashboard.html',{'requests':qs})

@login_required
def coordinator_detail(request, pk):
    pr = get_object_or_404(PrintRequest, pk=pk)
    return render(request,'coordinator/detail.html',{'pr':pr})

@login_required
def coordinator_action(request, pk):
    # lidar com aprovar/reprovar e enviar justificativa
    pr = get_object_or_404(PrintRequest, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        note = request.POST.get('note','')
        if action == 'approve':
            pr.status = 'approved'
            pr.coordinator_note = note
            pr.save()
            # enviar notificacao via email e link whatsapp
            subject = 'Pedido de impressão aprovado'
            message = f'Seu pedido foi aprovado. Observação: {note}'
            try:
                send_mail(subject, message, settings.EMAIL_HOST_USER, [pr.email])
            except Exception:
                pass
        elif action == 'reject':
            pr.status = 'rejected'
            pr.coordinator_note = note
            pr.save()
            # enviar notificação
            # montar link whatsapp com mensagem (URL encoded)
            text = f'Seu pedido foi reprovado. Motivo: {note}'
            wa_link = 'https://wa.me/' + ''.join(filter(str.isdigit, pr.whatsapp)) + '?text=' + urllib.parse.quote(text)
            # o coordenador pode abrir esse link (renderizado na tela) ou usar backend para chamar API externa
        elif action == 'printing':
            pr.status = 'printing'
            pr.coordinator_note = note
            pr.save()
        elif action == 'finish':
            pr.status = 'finished'
            pr.coordinator_note = note
            pr.save()
        messages.success(request,'Ação aplicada com sucesso.')
    return redirect('print_manager:coordinator_detail', pk=pk)
