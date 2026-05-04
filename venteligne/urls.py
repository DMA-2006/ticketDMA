from django.urls import path
from .views import *
urlpatterns = [
    path('', auth_email, name='auth_email'),
  path('otp/', auth_otp, name='auth_otp'),
  path('auth/logout/', auth_logout, name='auth_logout'),
  path("index/",index,name='index'),
  path('detail/<int:event_id>/', detail, name='detail'),
  path('ticket/<int:event_id>/', ticket, name='ticket'),
  
]
