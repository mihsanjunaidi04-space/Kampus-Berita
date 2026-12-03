from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify


def validate_image_size(value):
    """Validasi ukuran file gambar maksimal 5 MB."""
    limit = 5 * 1024 * 1024  # 5 MB
    if value.size > limit:
        raise ValidationError('Ukuran file gambar maksimal 5 MB.')


class News(models.Model):
    """Model berita kampus yang menerapkan konsep OOP.

    Class ini merepresentasikan sebuah artikel berita yang dikelola melalui
    dashboard admin Django. Setiap instance dari class ini adalah sebuah object
    yang menyimpan atribut berita seperti judul, keterangan, slug, gambar, dan
    tanggal upload.
    """

    judul = models.CharField(
        max_length=200,
        verbose_name='Judul Berita',
        help_text='Masukkan judul berita kampus.',
    )
    keterangan = models.TextField(
        verbose_name='Keterangan / Isi Berita',
        help_text='Masukkan isi lengkap berita kampus.',
    )
    slug = models.SlugField(
        max_length=200,
        unique=True,
        verbose_name='Slug URL',
        help_text='Identifikasi URL yang unik untuk halaman detail berita.',
    )
    images = models.ImageField(
        upload_to='news/',
        verbose_name='Gambar Berita',
        help_text='Unggah gambar illustrasi berita (format: JPG, PNG, maksimal 5 MB).',
        blank=True,
        null=True,
        validators=[validate_image_size],
    )
    tanggal_upload = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Tanggal Upload',
        help_text='Tanggal dan waktu berita diunggah secara otomatis.',
    )

    class Meta:
        ordering = ['-tanggal_upload']
        verbose_name = 'Berita'
        verbose_name_plural = 'Daftar Berita'

    def __str__(self):
        """Method representasi object News sebagai string (judul berita)."""
        return self.judul

    def save(self, *args, **kwargs):
        """Generate slug otomatis dari judul jika belum diisi,
        dan pastikan slug tetap unik di antara semua berita."""
        if not self.slug:
            self.slug = slugify(self.judul)

        # Pastikan slug unik: jika sudah ada, tambahkan angka di akhir.
        original_slug = self.slug
        counter = 1
        while News.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
            self.slug = f'{original_slug}-{counter}'
            counter += 1

        super().save(*args, **kwargs)
