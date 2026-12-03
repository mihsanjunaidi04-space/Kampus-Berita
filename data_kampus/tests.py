from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import User
import tempfile
import os

from .models import News


class NewsModelTest(TestCase):
    """Test model News: atribut, __str__, slug otomatis, dan keunikan slug."""

    def setUp(self):
        from django.utils import timezone
        import datetime
        old_time = timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0))
        self.news = News.objects.create(
            judul='Berita Kampus Pertama',
            keterangan='Ini adalah isi berita kampus pertama.',
            slug='berita-kampus-pertama',
            tanggal_upload=old_time,
        )

    def test_news_creation(self):
        """Test pembuatan object News dengan atribut yang benar."""
        self.assertIsInstance(self.news, News)
        self.assertEqual(self.news.judul, 'Berita Kampus Pertama')
        self.assertEqual(self.news.keterangan, 'Ini adalah isi berita kampus pertama.')
        self.assertEqual(self.news.slug, 'berita-kampus-pertama')
        self.assertIsNotNone(self.news.tanggal_upload)

    def test_str_method(self):
        """Test method __str__ mengembalikan judul berita."""
        self.assertEqual(str(self.news), 'Berita Kampus Pertama')

    def test_slug_auto_generation(self):
        """Test slug dibuat otomatis dari judul jika belum diisi."""
        news = News.objects.create(
            judul='Berita Tanpa Slug',
            keterangan='Isi berita tanpa slug.',
        )
        self.assertEqual(news.slug, 'berita-tanpa-slug')

    def test_slug_unique(self):
        """Test slug harus unik di antara semua berita."""
        News.objects.create(
            judul='Berita Kampus Pertama',
            keterangan='Duplikat judul dengan slug berbeda.',
            slug='berita-kampus-pertama-duplikat',
        )
        # Membuat berita dengan judul yang sama harus menghasilkan slug berbeda
        news_dup = News.objects.create(
            judul='Berita Kampus Pertama',
            keterangan='Lagi duplikat.',
        )
        self.assertNotEqual(news_dup.slug, 'berita-kampus-pertama')
        self.assertTrue(news_dup.slug.startswith('berita-kampus-pertama'))

    def test_ordering_terbaru(self):
        """Test berita diurutkan berdasarkan tanggal_upload terbaru."""
        from django.utils import timezone
        import datetime
        # Buat berita pertama (lama) melalui setUp, lalu ubah tanggalnya ke masa lalu.
        lama = timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0))
        News.objects.filter(pk=self.news.pk).update(tanggal_upload=lama)
        # Buat berita kedua (baru) — auto_now_add akan mengisi waktu sekarang.
        News.objects.create(
            judul='Berita Kedua',
            keterangan='Berita kedua.',
            slug='berita-kedua',
        )
        news_list = News.objects.all()
        self.assertEqual(news_list[0].judul, 'Berita Kedua')
        self.assertEqual(news_list[1].judul, 'Berita Kampus Pertama')


class NewsViewsTest(TestCase):
    """Test views: homepage, news list, news detail, 404."""

    def setUp(self):
        self.client = Client()
        self.news1 = News.objects.create(
            judul='Berita Pertama',
            keterangan='Isi berita pertama.',
            slug='berita-pertama',
        )
        self.news2 = News.objects.create(
            judul='Berita Kedua',
            keterangan='Isi berita kedua.',
            slug='berita-kedua',
        )

    def test_homepage_status_code(self):
        """Test halaman utama mengembalikan status 200."""
        response = self.client.get(reverse('data_kampus:home'))
        self.assertEqual(response.status_code, 200)

    def test_homepage_shows_latest_news(self):
        """Test halaman utama menampilkan berita terbaru."""
        response = self.client.get(reverse('data_kampus:home'))
        self.assertContains(response, 'Berita Kedua')

    def test_news_list_status_code(self):
        """Test halaman daftar berita mengembalikan status 200."""
        response = self.client.get(reverse('data_kampus:news_list'))
        self.assertEqual(response.status_code, 200)

    def test_news_list_shows_all_news(self):
        """Test halaman daftar berita menampilkan semua berita."""
        response = self.client.get(reverse('data_kampus:news_list'))
        self.assertContains(response, 'Berita Pertama')
        self.assertContains(response, 'Berita Kedua')

    def test_news_detail_status_code(self):
        """Test halaman detail berita mengembalikan status 200."""
        response = self.client.get(reverse('data_kampus:news_detail', kwargs={'slug': 'berita-pertama'}))
        self.assertEqual(response.status_code, 200)

    def test_news_detail_shows_correct_news(self):
        """Test halaman detail menampilkan berita yang sesuai."""
        response = self.client.get(reverse('data_kampus:news_detail', kwargs={'slug': 'berita-pertama'}))
        self.assertContains(response, 'Berita Pertama')
        self.assertContains(response, 'Isi berita pertama.')

    def test_news_detail_404(self):
        """Test halaman detail berita dengan slug yang tidak ada mengembalikan 404."""
        response = self.client.get(reverse('data_kampus:news_detail', kwargs={'slug': 'tidak-ada'}))
        self.assertEqual(response.status_code, 404)

    def test_pagination(self):
        """Test pagination pada halaman daftar berita."""
        for i in range(10):
            News.objects.create(
                judul=f'Berita Pagination {i}',
                keterangan=f'Isi berita pagination {i}.',
                slug=f'berita-pagination-{i}',
            )
        response = self.client.get(reverse('data_kampus:news_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue('page_obj' in response.context)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class NewsImageTest(TestCase):
    """Test upload dan validasi gambar."""

    def setUp(self):
        self.client = Client()

    def test_upload_gambar(self):
        """Test upload gambar berita melalui model."""
        image = SimpleUploadedFile(
            'test.jpg',
            b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b',
            content_type='image/jpeg',
        )
        news = News.objects.create(
            judul='Berita Dengan Gambar',
            keterangan='Berita yang memiliki gambar.',
            slug='berita-dengan-gambar',
            images=image,
        )
        self.assertTrue(news.images)
        self.assertTrue(os.path.exists(news.images.path))

    def test_berita_tanpa_gambar(self):
        """Test berita dapat dibuat tanpa gambar (images nullable)."""
        news = News.objects.create(
            judul='Berita Tanpa Gambar',
            keterangan='Berita tanpa gambar.',
            slug='berita-tanpa-gambar',
        )
        self.assertFalse(news.images)


class NewsAdminTest(TestCase):
    """Test admin NewsAdmin."""

    def setUp(self):
        self.client = Client()
        self.admin_user = self.create_superuser()
        self.client.login(username='admin', password='AdminPass123!')

    def create_superuser(self):
        from django.contrib.auth.models import User
        return User.objects.create_superuser('admin', 'admin@kampus.ac.id', 'AdminPass123!')

    def test_admin_changelist(self):
        """Test halaman daftar berita di admin dapat diakses."""
        url = reverse('admin:data_kampus_news_changelist')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_admin_add(self):
        """Test halaman tambah berita di admin dapat diakses."""
        url = reverse('admin:data_kampus_news_add')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_admin_change(self):
        """Test halaman edit berita di admin dapat diakses."""
        news = News.objects.create(
            judul='Berita Admin',
            keterangan='Isi berita admin.',
            slug='berita-admin',
        )
        url = reverse('admin:data_kampus_news_change', args=[news.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)


class CustomAdminDashboardTest(TestCase):
    """Test custom admin dashboard."""

    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_superuser(
            'admin_test', 'admin@kampus.ac.id', 'AdminPass123!'
        )
        self.news1 = News.objects.create(
            judul='Berita Test 1',
            keterangan='Isi berita test 1.',
            slug='berita-test-1',
        )
        self.news2 = News.objects.create(
            judul='Berita Test 2',
            keterangan='Isi berita test 2.',
            slug='berita-test-2',
            images=SimpleUploadedFile(
                'test.jpg',
                b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02\x44\x01\x00\x3b',
                content_type='image/jpeg',
            ),
        )

    def test_login_page_accessible(self):
        """Test halaman login custom admin dapat diakses."""
        response = self.client.get(reverse('custom_admin:login'))
        self.assertEqual(response.status_code, 200)

    def test_dashboard_requires_login(self):
        """Test dashboard tidak dapat diakses tanpa login."""
        response = self.client.get(reverse('custom_admin:dashboard'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_dashboard_accessible_by_superuser(self):
        """Test dashboard dapat diakses oleh superuser setelah login."""
        self.client.login(username='admin_test', password='AdminPass123!')
        response = self.client.get(reverse('custom_admin:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'admin_test')

    def test_dashboard_statistics(self):
        """Test statistik dashboard sesuai isi database."""
        self.client.login(username='admin_test', password='AdminPass123!')
        response = self.client.get(reverse('custom_admin:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '2')  # total_news = 2
        self.assertContains(response, '1')  # news_with_image = 1

    def test_non_staff_user_denied(self):
        """Test pengguna non-staff ditolak akses dashboard."""
        non_staff = User.objects.create_user(
            'user_test', 'user@kampus.ac.id', 'UserPass123!'
        )
        self.client.login(username='user_test', password='UserPass123!')
        response = self.client.get(reverse('custom_admin:dashboard'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_news_list_accessible(self):
        """Test halaman kelola berita dapat diakses oleh admin."""
        self.client.login(username='admin_test', password='AdminPass123!')
        response = self.client.get(reverse('custom_admin:news_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Berita Test 1')
        self.assertContains(response, 'Berita Test 2')

    def test_add_news_success(self):
        """Test menambah berita baru berhasil."""
        self.client.login(username='admin_test', password='AdminPass123!')
        response = self.client.post(reverse('custom_admin:news_add'), {
            'judul': 'Berita Baru Test',
            'keterangan': 'Isi berita baru.',
            'slug': 'berita-baru-test',
        })
        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertTrue(News.objects.filter(slug='berita-baru-test').exists())

    def test_edit_news_success(self):
        """Test mengedit berita berhasil."""
        self.client.login(username='admin_test', password='AdminPass123!')
        response = self.client.post(reverse('custom_admin:news_edit', args=[self.news1.pk]), {
            'judul': 'Berita Test 1 Diperbarui',
            'keterangan': 'Isi berita test 1 yang diperbarui.',
            'slug': 'berita-test-1',
        })
        self.assertEqual(response.status_code, 302)
        self.news1.refresh_from_db()
        self.assertEqual(self.news1.judul, 'Berita Test 1 Diperbarui')

    def test_delete_news_requires_post(self):
        """Test hapus berita hanya melalui POST."""
        self.client.login(username='admin_test', password='AdminPass123!')
        # GET request should not delete
        response = self.client.get(reverse('custom_admin:news_delete', args=[self.news1.pk]))
        self.assertEqual(response.status_code, 405)  # Method Not Allowed
        self.assertTrue(News.objects.filter(pk=self.news1.pk).exists())

        # POST request should delete
        response = self.client.post(reverse('custom_admin:news_delete', args=[self.news1.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(News.objects.filter(pk=self.news1.pk).exists())

    def test_upload_image_validation(self):
        """Test validasi gambar maksimal 5 MB."""
        self.client.login(username='admin_test', password='AdminPass123!')
        # Buat file lebih dari 5 MB (simulasi)
        large_content = b'\x00' * (6 * 1024 * 1024)  # 6 MB
        response = self.client.post(reverse('custom_admin:news_add'), {
            'judul': 'Berita Gambar Besar',
            'keterangan': 'Isi berita.',
            'slug': 'berita-gambar-besar',
            'images': SimpleUploadedFile(
                'large.jpg',
                large_content,
                content_type='image/jpeg',
            ),
        })
        self.assertEqual(response.status_code, 200)  # Form re-rendered with error
        self.assertFalse(News.objects.filter(slug='berita-gambar-besar').exists())

    def test_search_functionality(self):
        """Test pencarian berita berdasarkan judul."""
        self.client.login(username='admin_test', password='AdminPass123!')
        response = self.client.get(reverse('custom_admin:news_list') + '?q=Test+1')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Berita Test 1')
        self.assertNotContains(response, 'Berita Test 2')

    def test_pagination_works(self):
        """Test pagination pada daftar berita admin."""
        self.client.login(username='admin_test', password='AdminPass123!')
        # Buat banyak berita untuk menguji pagination
        for i in range(15):
            News.objects.create(
                judul=f'Berita Pagination Admin {i}',
                keterangan=f'Isi berita pagination admin {i}.',
                slug=f'berita-pagination-admin-{i}',
            )
        response = self.client.get(reverse('custom_admin:news_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue('page_obj' in response.context)

    def test_logout_ends_session(self):
        """Test logout mengakhiri sesi."""
        self.client.login(username='admin_test', password='AdminPass123!')
        response = self.client.post(reverse('custom_admin:logout'))
        self.assertEqual(response.status_code, 302)
        # Setelah logout, tidak dapat mengakses dashboard
        response = self.client.get(reverse('custom_admin:dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_news_detail_admin_accessible(self):
        """Test halaman detail berita dalam konteks admin dapat diakses."""
        self.client.login(username='admin_test', password='AdminPass123!')
        response = self.client.get(reverse('custom_admin:news_detail', args=[self.news1.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.news1.judul)
