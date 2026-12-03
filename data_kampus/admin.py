from django.contrib import admin
from django.utils.html import format_html
from .models import News


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    """Konfigurasi dashboard admin untuk mengelola berita kampus."""

    list_display = ('judul', 'tanggal_upload', 'image_thumbnail')
    list_display_links = ('judul',)
    search_fields = ('judul', 'keterangan')
    list_filter = ('tanggal_upload',)
    prepopulated_fields = {'slug': ('judul',)}
    ordering = ('-tanggal_upload',)
    readonly_fields = ('tanggal_upload',)
    fields = ('judul', 'slug', 'keterangan', 'images', 'tanggal_upload')

    def image_thumbnail(self, obj):
        """Tampilkan pratinjau gambar kecil di daftar admin."""
        if obj.images:
            return format_html(
                '<img src="{}" width="50" height="50" style="object-fit:cover;border-radius:4px;" />',
                obj.images.url,
            )
        return '-'

    image_thumbnail.short_description = 'Gambar'
