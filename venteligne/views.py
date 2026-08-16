import base64
from django.http import HttpResponse
from django.views.decorators.cache import never_cache
from django.shortcuts import render, get_object_or_404, redirect

from django.conf import settings
from django.core.mail import get_connection, EmailMessage
from .models import *
from django.core.paginator import Paginator
from django.db.models import Q
import qrcode
from io import BytesIO
import uuid
import pyotp
import random
from django.core.mail import send_mail
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from venteligne.email_backend import InsecureSSLEmailBackend
from django.core.mail import get_connection, EmailMessage




def get_email_config():
    try:
        return EmailConfig.objects.filter(is_active=True).first()
    except:
        return None


def send_otp_email(to_email, user_nom, code):
    connection = get_connection(
        backend='venteligne.email_backend.InsecureSSLEmailBackend',
        host='smtp.gmail.com',
        port=587,
        username='md01438743@gmail.com',
        password='pyoe yjws nghd smrb',
        use_tls=True,
    )

    email = EmailMessage(
        subject='Votre code de connexion — Le Curateur Cinétique',
        body=f'Bonjour {user_nom},\n\nVotre code de connexion est : {code}\n\nIl expire dans 10 minutes.',
        from_email='md01438743@gmail.com',
        to=[to_email],
        connection=connection,
    )
    email.send()
@csrf_exempt
@never_cache
def auth_email(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        nom = request.POST.get('nom', '')

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'nom': nom if nom else email.split('@')[0],
                'password_hash': '',
            }
        )

        code = str(random.randint(100000, 999999))
        OTPCode.objects.create(user=user, code=code)

        # Utiliser la fonction qui lit depuis la base
        send_otp_email(email, user.nom, code)

        request.session['otp_email'] = email
        return redirect('auth_otp')

    return render(request, 'email.html')

@never_cache
def auth_otp(request):
    email = request.session.get('otp_email')
    if not email:
        return redirect('auth_email')

    if request.method == 'POST':
        
        if 'resend' in request.POST:
            return resend_otp(request, email)
        
        code = request.POST.get('code', '').strip()

        try:
            user = User.objects.get(email=email)
            # Chercher le dernier OTP valide
            otp = OTPCode.objects.filter(
                user=user, code=code, is_used=False
            ).last()

            if otp and otp.is_valid():
                otp.is_used = True
                otp.save()

                # Connecter l'utilisateur via session
                request.session['user_id'] = user.id
                request.session['user_nom'] = user.nom
                request.session['user_email'] = user.email
                del request.session['otp_email']

                messages.success(request, f'Bienvenue {user.nom} !')
                return redirect('index')
            else:
                messages.error(request, 'Code invalide ou expiré.')

        except User.DoesNotExist:
            messages.error(request, 'Utilisateur introuvable.')

    otp_countdown = 10 * 60  
    
    return render(request, 'otp.html', {
        'email': email,
        'otp_countdown': otp_countdown
    })


def resend_otp(request, email=None):
    if email is None:
        email = request.session.get('otp_email')
    if not email:
        return redirect('auth_email')

    try:
        user = User.objects.get(email=email)
        code = str(random.randint(100000, 999999))
        OTPCode.objects.filter(user=user, is_used=False).update(is_used=True)
        OTPCode.objects.create(user=user, code=code)

        # Utiliser la fonction qui lit depuis la base
        send_otp_email(email, user.nom, code)

        messages.success(request, 'Nouveau code envoyé !')
    except User.DoesNotExist:
        messages.error(request, 'Utilisateur introuvable.')
        return redirect('auth_email')

    return redirect('auth_otp')


# ---- DÉCONNEXION ----
def auth_logout(request):
    request.session.flush()
    return redirect('auth_email')



def index(request):
    Evene = Event.objects.all()
    item = request.GET.get('item')
    if item:
        Evene = Evene.filter(
            Q(title__icontains=item) |
            Q(venue__nom__icontains=item)
        )
    return render(request, 'index.html', {'Evene': Evene})



def detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    return render(request, 'achat.html', {'event': event})




def ticket(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    tiers = event.ticket_tiers.all()
    
    # Récupérer l'utilisateur connecté depuis la session
    user_email = request.session.get('user_email', '')
    user_nom = request.session.get('user_nom', '')
    
    # Séparer prénom et nom
    nom_parts = user_nom.split(' ', 1)
    user_first_name = nom_parts[0] if nom_parts else ''
    user_last_name = nom_parts[1] if len(nom_parts) > 1 else ''
    if request.method == 'POST':
        # Récupérer les données du formulaire
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        tier_id = request.POST.get('ticket_tier')
        quantity = int(request.POST.get('quantity', 1))
        
        tier = get_object_or_404(TicketTier, id=tier_id)
        total = tier.price * quantity

        # Créer ou récupérer l'utilisateur
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'nom': f"{first_name} {last_name}",
                'password_hash': uuid.uuid4().hex,
            }
        )
        if not created:
            user.nom = f"{first_name} {last_name}"
            user.save()

        # Créer la commande
        order = Order.objects.create(
            user=user,
            total_amount=total,
            payment_status='en attente',
        )

        # Créer les billets + QR codes
        tickets = []
        for _ in range(quantity):
            token = str(uuid.uuid4())
            ticket_obj = Ticket.objects.create(
                order=order,
                tier=tier,
                qr_code_token=token,
                status='valide',
            )
            # Générer QR code en base64
            qr = qrcode.make(token)
            buffer = BytesIO()
            qr.save(buffer, format='PNG')
            qr_b64 = base64.b64encode(buffer.getvalue()).decode()
            tickets.append({'ticket': ticket_obj, 'qr_code': qr_b64})

        # Mettre à jour les places disponibles
        tier.quantity_available = max(0, tier.quantity_available - quantity)
        tier.save()

        return render(request, 'valider.html', {
            'event': event,
            'tier': tier,
            'order': order,
            'user': user,
            'tickets': tickets,
            'quantity': quantity,
            'total': total,
            'user_email': user_email,
            'first_name': first_name,
            'last_name': last_name,          
            'phone': phone,
        })

    return render(request, 'ticket.html', {'event': event, 'tiers': tiers})
