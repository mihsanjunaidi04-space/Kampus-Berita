import math
from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import News


def get_reading_time(text):
    """Hitung estimasi waktu baca berdasarkan jumlah kata."""
    words = len(text.split())
    minutes = math.ceil(words / 200)  # rata-rata 200 kata per menit
    return max(1, minutes)


def home(request):
    """Halaman utama dengan berita unggulan dan terbaru."""
    featured_news = News.objects.all().order_by('-tanggal_upload')[:3]
    latest_news = News.objects.all().order_by('-tanggal_upload')[:6]

    # Tambahkan reading time ke setiap berita
    for news in latest_news:
        news.reading_time = get_reading_time(news.keterangan)

    context = {
        'featured_news': featured_news,
        'latest_news': latest_news,
    }
    return render(request, 'data_kampus/home.html', context)


def news_list(request):
    """Halaman daftar seluruh berita dengan pencarian dan pagination."""
    query = request.GET.get('q', '').strip()
    news_queryset = News.objects.all().order_by('-tanggal_upload')

    if query:
        news_queryset = news_queryset.filter(
            Q(judul__icontains=query) | Q(keterangan__icontains=query)
        )

    # Tambahkan reading time
    for news in news_queryset:
        news.reading_time = get_reading_time(news.keterangan)

    paginator = Paginator(news_queryset, 9)  # 9 berita per halaman (grid 3x3)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Tambahkan reading time untuk halaman saat ini
    for news in page_obj:
        news.reading_time = get_reading_time(news.keterangan)

    context = {
        'page_obj': page_obj,
        'query': query,
        'total_results': news_queryset.count(),
    }
    return render(request, 'data_kampus/news_list.html', context)


def news_detail(request, slug):
    """Halaman detail berita berdasarkan slug."""
    news = get_object_or_404(News, slug=slug)
    news.reading_time = get_reading_time(news.keterangan)

    # Berita terkait (kecuali berita itu sendiri)
    related_news = News.objects.exclude(pk=news.pk).order_by('-tanggal_upload')[:4]
    for item in related_news:
        item.reading_time = get_reading_time(item.keterangan)

    context = {
        'news': news,
        'related_news': related_news,
    }
    return render(request, 'data_kampus/news_detail.html', context)
