from django import forms
from django.core.exceptions import ValidationError
from .models import News


class NewsForm(forms.ModelForm):
    """ModelForm untuk membuat dan mengedit berita melalui dashboard admin custom."""

    class Meta:
        model = News
        fields = ('judul', 'keterangan', 'slug', 'images')
        widgets = {
            'judul': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Masukkan judul berita kampus',
            }),
            'keterangan': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Masukkan isi lengkap berita kampus',
            }),
            'slug': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'identifikasi-url-berita',
            }),
            'images': forms.ClearableFileInput(attrs={
                'class': 'form-control',
            }),
        }

    def clean_slug(self):
        slug = self.cleaned_data.get('slug', '').strip()
        if not slug:
            raise ValidationError('Slug tidak boleh kosong.')
        # Pastikan slug unik, kecuali untuk instance yang sedang diedit
        queryset = News.objects.filter(slug=slug)
        if self.instance and self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise ValidationError('Slug sudah digunakan oleh berita lain.')
        return slug

    def clean_images(self):
        image = self.cleaned_data.get('images')
        if image:
            max_size = 5 * 1024 * 1024  # 5 MB
            if image.size > max_size:
                raise ValidationError('Ukuran file gambar maksimal 5 MB.')
        return image
