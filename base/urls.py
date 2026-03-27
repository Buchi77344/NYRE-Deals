from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path("api/buyer-inquiry/",   views.buyer_inquiry,   name="buyer_inquiry"),
    path("api/request-access/",  views.request_access,  name="request_access"),
    path("api/seller-inquiry/",  views.seller_inquiry,  name="seller_inquiry"),
    
] 