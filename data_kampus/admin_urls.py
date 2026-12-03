from django.urls import path
from . import admin_views

app_name = 'custom_admin'

urlpatterns = [
    path('', admin_views.dashboard, name='dashboard'),
    path('login/', admin_views.admin_login, name='login'),
    path('logout/', admin_views.admin_logout, name='logout'),
    path('berita/', admin_views.news_list, name='news_list'),
    path('berita/tambah/', admin_views.news_add, name='news_add'),
    path('berita/<int:pk>/edit/', admin_views.news_edit, name='news_edit'),
    path('berita/<int:pk>/hapus/', admin_views.news_delete, name='news_delete'),
    path('berita/<int:pk>/', admin_views.news_detail_admin, name='news_detail'),
]
