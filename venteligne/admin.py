from django.contrib import admin
from .models import *
# Register your models here.


# USERS
# @admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('nom', 'email', 'is_premium', 'created_at')
    search_fields = ('nom', 'email')


# VENUES
# @admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ('nom', 'vile', 'capacity')
    search_fields = ('nom', 'vile')


# EVENTS
# @admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'event_date', 'status')
    list_filter = ('status', 'category')
    search_fields = ('title',)


# TICKET TIERS
# @admin.register(TicketTier)
class TicketTierAdmin(admin.ModelAdmin):
    list_display = ('name', 'event', 'price', 'quantity_available')


# ORDERS
# @admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('Order_id', 'user', 'total_amount', 'payment_status', 'created_at')
    list_filter = ('payment_status',)


# TICKETS
# @admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('Ticket_id', 'order', 'tier', 'status')


# SAVED EVENTS
# @admin.register(SavedEvent)
class SavedEventAdmin(admin.ModelAdmin):
    list_display = ('user', 'event')

class EmailConfigAdmin(admin.ModelAdmin):
    list_display = ('host_user', 'host', 'port', 'is_active')

class OTPCodeAdmin(admin.ModelAdmin):
    list_display=('user','code','created_at','is_used'
 )

admin.site.register(User, UserAdmin)
admin.site.register(Venue, VenueAdmin)
admin.site.register(Event, EventAdmin)
admin.site.register(TicketTier, TicketTierAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(Ticket, TicketAdmin)
admin.site.register(SavedEvent, SavedEventAdmin)
admin.site.register(EmailConfig, EmailConfigAdmin)
admin.site.register(OTPCode, OTPCodeAdmin)
