# Website Berita Kampus - Tugas P7 OOP Django

Website dinamis berita kampus yang dibangun dengan Django, menerapkan konsep OOP (Class, Object, Attribute, Method, Inheritance) dan arsitektur Django MTV (Model, Template, View). Proyek ini dibuat untuk memenuhi tugas kuliah P7: "WEBSITE DINAMIS DENGAN PENERAPAN OOP".

## Tujuan Tugas P7

Membangun website berita kampus yang berfungsi dengan baik, mudah dipahami mahasiswa pemula, dan sesuai dengan materi dosen yang mencakup:
1. Konsep OOP: Class, Object, Attribute, Method, Inheritance.
2. Django Model.
3. Django MTV: Model, Template, View.
4. Pengelolaan berita melalui Dashboard Admin.
5. Model News dengan atribut: judul, keterangan, slug, images, tanggal_upload.
6. Halaman utama menampilkan berita.
7. Halaman daftar berita.
8. Halaman detail berita berdasarkan slug.

## Teknologi yang Digunakan

- Python 3.12
- Django 6.1.3
- SQLite (database bawaan Django)
- Pillow 13.0.0 (upload gambar)
- HTML & CSS
- Bootstrap 5.3.2 (via CDN)

## Struktur Folder

```
P7-Django-OOP/
├── .venv/                  # Virtual environment
├── manage.py               # Titik masuk perintah Django
├── requirements.txt        # Daftar dependensi Python
├── README.md               # Dokumentasi proyek
├── .gitignore              # File yang diabaikan git
├── db.sqlite3              # Database SQLite
├── media/                  # Folder gambar yang diunggah
│   └── news/
├── campus_website/         # Django project (konfigurasi)
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py         # Konfigurasi proyek (INSTALLED_APPS, DATABASES, MEDIA, STATIC)
│   ├── urls.py             # Routing utama proyek
│   └── wsgi.py
└── data_kampus/            # Django app (berita)
    ├── __init__.py
    ├── apps.py
    ├── models.py           # Model News (OOP)
    ├── admin.py            # Konfigurasi dashboard admin
    ├── views.py            # View (home, news_list, news_detail)
    ├── urls.py             # Routing aplikasi
    ├── tests.py            # Automated test
    ├── migrations/         # File migrasi database
    ├── templates/
    │   └── data_kampus/
    │       ├── base.html   # Template dasar (inheritance)
    │       ├── home.html   # Halaman utama
    │       ├── news_list.html  # Halaman daftar berita
    │       └── news_detail.html  # Halaman detail berita
    └── static/
        └── data_kampus/
            └── style.css   # CSS kustom
```

## Instalasi

### 1. Pastikan Python terpasang

Periksa versi Python:

```powershell
python --version
```

Jika Python belum terpasang, unduh dari situs resmi: https://www.python.org/downloads/windows/

### 2. Buat dan aktifkan virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Jika muncul error eksekusi script, jalankan:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 3. Instal dependensi

```powershell
pip install -r requirements.txt
```

Atau secara manual:

```powershell
pip install django pillow
```

## Migration Database

```powershell
python manage.py makemigrations data_kampus
python manage.py migrate
```

## Membuat Akun Admin (Superuser)

```powershell
python manage.py createsuperuser
```

Masukkan username, email, dan password ketika diminta. Password tidak akan ditampilkan di layar.

## Menjalankan Server

```powershell
python manage.py runserver
```

Buka browser dan kunjungi: http://127.0.0.1:8000/

## Mengakses Halaman Admin

Kunjungi: http://127.0.0.1:8000/admin/

Login dengan akun superuser yang telah dibuat. Dari dashboard admin Anda dapat:
- Menambahkan berita baru.
- Melihat daftar seluruh berita.
- Mengedit berita yang sudah ada.
- Menghapus berita.
- Mengunggah gambar berita.

## Fitur Website

1. **Halaman Utama (/)**: Menampilkan 5 berita terbaru dengan kartu berita, tombol "Baca Selengkapnya", dan tautan ke daftar semua berita.
2. **Halaman Daftar Berita (/berita/)**: Menampilkan seluruh berita dengan pagination (6 berita per halaman), gambar, judul, ringkasan, dan tanggal upload.
3. **Halaman Detail Berita (/berita/<slug>/)**: Menampilkan judul lengkap, gambar utama, tanggal upload, isi berita, tombol kembali, dan berita lainnya.
4. **Dashboard Admin (/admin/)**: Pengelolaan berita lengkap (CRUD) dengan pratinjau gambar, pencarian, filter, dan pengisian otomatis slug.

## Model News (OOP)

File: `data_kampus/models.py`

Class `News` mewarisi `models.Model` (Inheritance).

**Atribut (Fields):**
| Atribut | Tipe | Keterangan |
|---------|------|------------|
| `judul` | CharField | Judul berita |
| `keterangan` | TextField | Isi lengkap berita |
| `slug` | SlugField (unique) | Identifier URL untuk detail berita |
| `images` | ImageField | Gambar berita (upload ke `media/news/`) |
| `tanggal_upload` | DateTimeField (auto_now_add) | Waktu upload otomatis |

**Method:**
- `__str__()`: Mengembalikan judul berita sebagai representasi string dari object.
- `save()`: Generate slug otomatis dari judul menggunakan `slugify()`, dan memastikan slug unik dengan menambahkan angka jika perlu.

**Konsep OOP yang diterapkan:**
- **Class**: `News` adalah blueprint untuk data berita.
- **Object**: Setiap baris data di database adalah object instance dari class `News`.
- **Attribute**: `judul`, `keterangan`, `slug`, `images`, `tanggal_upload` adalah atribut dari object News.
- **Method**: `__str__` dan `save` adalah method yang termasuk dalam class News.
- **Inheritance**: Class `News` mewarisi dari `django.db.models.Model`.

## Django MTV

- **Model**: `News` di `data_kampus/models.py` — mengatur struktur data dan interaksi database.
- **Template**: File HTML di `data_kampus/templates/data_kampus/` — mengatur tampilan menggunakan template inheritance (`base.html` di-extends oleh halaman lain).
- **View**: Fungsi di `data_kampus/views.py` — mengatur logika antar data dan template (`home`, `news_list`, `news_detail`).

## Upload Gambar

Konfigurasi di `campus_website/settings.py`:

```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

Gambar disimpan di folder `media/news/`. Validasi:
- Hanya file gambar yang diterima (divalidasi oleh Pillow melalui `ImageField`).
- Ukuran file maksimal 5 MB (divalidasi oleh `validate_image_size`).
- Berita dapat dibuat tanpa gambar (field nullable).

Penyajian file media melalui `static()` hanya untuk development.

## Testing

Jalankan seluruh automated test:

```powershell
python manage.py test data_kampus
```

Test mencakup:
1. Pembuatan model News dan atributnya.
2. Method `__str__()`.
3. Generate slug otomatis.
4. Keunikan slug.
5. Urutan berita terbaru.
6. Halaman homepage (status 200, menampilkan berita terbaru).
7. Halaman daftar berita (status 200, menampilkan semua berita, pagination).
8. Halaman detail berita (status 200, berita yang sesuai, error 404 untuk slug tidak valid).
9. Upload gambar dan berita tanpa gambar.
10. Akses halaman admin (changelist, add, change).

## Keamanan

- CSRF protection diaktifkan secara bawaan Django.
- XSS terhindar oleh escaping otomatis pada template Django.
- Akses admin dilindungi login superuser.
- Konfigurasi ini untuk development (`DEBUG = True`), belum siap production.

## Catatan

- Password superuser tidak disimpan dalam source code atau README.
- Jangan commit file `db.sqlite3`, `.venv/`, dan `media/` ke version control (sudah diatur di `.gitignore`).
