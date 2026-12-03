from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import News
from .forms import NewsForm


def staff_required(view_func):
    """Decorator yang membatasi akses hanya untuk staff/superuser."""
    decorated_view = user_passes_test(
        lambda u: u.is_authenticated and u.is_staff,
        login_url='custom_admin:login',
    )(view_func)
    return decorated_view


@staff_required
def dashboard(request):
    """Halaman dashboard utama dengan statistik dan berita terbaru."""
    total_news = News.objects.count()
    news_with_image = News.objects.exclude(images='').exclude(images__isnull=True).count()
    latest_news = News.objects.order_by('-tanggal_upload')[:5]
    recent_news = News.objects.order_by('-tanggal_upload')[:5]

    context = {
        'total_news': total_news,
        'news_with_image': news_with_image,
        'latest_news': latest_news,
        'recent_news': recent_news,
        'user': request.user,
    }
    return render(request, 'data_kampus/admin/dashboard.html', context)


@staff_required
def news_list(request):
    """Halaman pengelolaan seluruh berita dengan pencarian dan pagination."""
    query = request.GET.get('q', '').strip()
    news_queryset = News.objects.all().order_by('-tanggal_upload')

    if query:
        news_queryset = news_queryset.filter(
            Q(judul__icontains=query) | Q(keterangan__icontains=query)
        )

    paginator = Paginator(news_queryset, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
        'user': request.user,
    }
    return render(request, 'data_kampus/admin/news_list.html', context)


@staff_required
def news_add(request):
    """Halaman tambah berita baru melalui form custom."""
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES)
        if form.is_valid():
            news = form.save()
            messages.success(request, f'Berita "{news.judul}" berhasil ditambahkan.')
            return redirect('custom_admin:news_list')
    else:
        form = NewsForm()

    context = {
        'form': form,
        'user': request.user,
        'title': 'Tambah Berita',
    }
    return render(request, 'data_kampus/admin/news_form.html', context)


@staff_required
def news_edit(request, pk):
    """Halaman edit berita yang sudah ada."""
    news = get_object_or_404(News, pk=pk)
    if request.method == 'POST':
        form = NewsForm(request.POST, request.FILES, instance=news)
        if form.is_valid():
            news = form.save()
            messages.success(request, f'Berita "{news.judul}" berhasil diperbarui.')
            return redirect('custom_admin:news_list')
    else:
        form = NewsForm(instance=news)

    context = {
        'form': form,
        'news': news,
        'user': request.user,
        'title': 'Edit Berita',
    }
    return render(request, 'data_kampus/admin/news_form.html', context)


@staff_required
@require_POST
def news_delete(request, pk):
    """Hapus berita hanya melalui POST dengan konfirmasi."""
    news = get_object_or_404(News, pk=pk)
    judul = news.judul
    news.delete()
    messages.success(request, f'Berita "{judul}" berhasil dihapus.')
    return redirect('custom_admin:news_list')


@staff_required
def news_detail_admin(request, pk):
    """Halaman detail berita dalam konteks admin."""
    news = get_object_or_404(News, pk=pk)
    context = {
        'news': news,
        'user': request.user,
    }
    return render(request, 'data_kampus/admin/news_detail.html', context)


def admin_login(request):
    """Halaman login custom untuk dashboard admin."""
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('custom_admin:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        from django.contrib.auth import authenticate, login as auth_login
        user = authenticate(request, username=username, password=password)
        if user is not None and user.is_staff:
            auth_login(request, user)
            messages.success(request, f'Selamat datang, {user.get_full_name() or user.username}!')
            next_url = request.GET.get('next', 'custom_admin:dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Username atau password salah, atau akun tidak memiliki akses admin.')

    return render(request, 'data_kampus/admin/login.html', {'user': request.user})


@require_POST
def admin_logout(request):
    """Logout menggunakan POST dengan CSRF."""
    auth_logout(request)
    messages.success(request, 'Anda telah berhasil keluar dari dashboard admin.')
    return redirect('custom_admin:login')
