from django.db import models
import uuid
import pyotp
from django.utils import timezone
from datetime import timedelta
# Create your models here.
# -------------------
# USERS
# -------------------

class User(models.Model):
    user_id = models.UUIDField(primary_key=False, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password_hash = models.TextField()
    avatar_url = models.URLField(blank=True, null=True)
    is_premium = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nom
    

class OTPCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otps')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        # OTP valide pendant 10 minutes
        expiry = self.created_at + timedelta(minutes=10)
        return not self.is_used and timezone.now() < expiry

    def __str__(self):
        return f"OTP {self.code} pour {self.user.email}"
    


class EmailConfig(models.Model):
    host = models.CharField(max_length=255, default='smtp.gmail.com')
    port = models.IntegerField(default=587)
    use_tls = models.BooleanField(default=True)
    host_user = models.EmailField()
    host_password = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.host_user

    class Meta:
        verbose_name = "Configuration Email"

# -------------------
# VENUES
# -------------------
class Venue(models.Model):
    venue_id = models.UUIDField(primary_key=False, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=255)
    address = models.TextField()
    vile = models.CharField(max_length=100)
    capacity = models.IntegerField()
    image=models.URLField(blank=True, null=True)
    map_coordinates = models.JSONField(blank=True, null=True)

    def __str__(self):
        return self.nom


# -------------------
# EVENTS
# -------------------
class Event(models.Model):

    STATUS_CHOICES = [
        ('programmé',  'Programmé'),
        ('en cours' , 'En cours'),
        ('terminé ', 'Terminé'),
        ('annulé ', 'Annulé'),
    ]

    event_id = models.UUIDField(primary_key=False, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=100)
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name="events")
    event_date = models.DateTimeField()
    hero_image_url = models.URLField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)

    def __str__(self):
        return self.title


# -------------------
# TICKET TIERS(Niveau de billet)
# -------------------
class TicketTier(models.Model):
    TicketTier_id= models.UUIDField(primary_key=False, default=uuid.uuid4, editable=False)
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="ticket_tiers")
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity_available = models.IntegerField()
    def __str__(self):
        return f"{self.name} - {self.event.title}"


# -------------------
# ORDERS(commande)
# -------------------
class Order(models.Model):

    PAYMENT_STATUS = [
        ('en attente', 'En attente'),
        ('payé', 'Payé'),
        ('échoué', 'Échoué'),
    ]

    Order_id = models.UUIDField(primary_key=False, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS)
    stripe_payment_id = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id}"


# -------------------
# TICKETS
# -------------------
class Ticket(models.Model):

    STATUS_CHOICES = [
        ('valide', 'Valide'),
        ('utilisé', 'Utilisé'),
        ('remboursé', 'Remboursé'),
    ]

    Ticket_id = models.UUIDField(primary_key=False, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="tickets")
    tier = models.ForeignKey(TicketTier, on_delete=models.CASCADE, related_name="tickets")
    qr_code_token = models.CharField(max_length=255)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES)
    

    def __str__(self):
        return f"Ticket {self.id}"


# -------------------
# SAVED EVENTS (Many-to-Many)
# -------------------
class SavedEvent(models.Model):
    SavedEvent_id = models.UUIDField(primary_key=False, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.user.nom} saved {self.event.title}"