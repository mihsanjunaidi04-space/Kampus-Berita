from django.core.management.base import BaseCommand
from django.core.files import File
from django.conf import settings
from data_kampus.models import News
import os


class Command(BaseCommand):
    help = 'Seed demo berita kampus dengan gambar lokal (idempotent)'

    DEMO_NEWS = [
        {
            'judul': 'Kampus Gelar Seminar Teknologi Terbaru',
            'keterangan': 'Kampus menggelar seminar teknologi terbaru yang dihadiri oleh ratusan mahasiswa dari berbagai fakultas. Seminar ini membahas perkembangan kecerdasan buatan, pemrograman berorientasi objek, dan tren terbaru dalam dunia industri teknologi. Para pembicara berasal dari perusahaan teknologi terkemuka yang berbagi pengalaman nyata di lapangan.',
            'slug': 'kampus-gelar-seminar-teknologi-terbaru',
            'image': 'seminar-teknologi.jpg',
            'category': 'Teknologi',
        },
        {
            'judul': 'Prestasi Mahasiswa Lomba Kreativitas Nasional',
            'keterangan': 'Mahasiswa kampus kembali meraih prestasi nasional dalam Lomba Kreativitas Nasional yang diikuti oleh perguruan tinggi seluruh Indonesia. Tim mahasiswa dari fakultas teknik mengemukakan inovasi berkelanjutan yang berhasil menjuarai juara 1 dalam kategori teknologi informasi.',
            'slug': 'prestasi-mahasiswa-lomba-kreativitas-nasional',
            'image': 'prestasi-mahasiswa.jpg',
            'category': 'Pendidikan',
        },
        {
            'judul': 'Penerimaan Beasiswa Studi ke Luar Negeri Dibuka',
            'keterangan': 'Penerimaan beasiswa studi ke luar negeri untuk tahun akademik berikutnya kini dibuka. Beasiswa ini menawarkan kesempatan bagi mahasiswa berprestasi untuk melanjutkan studi di universitas terkemuka di luar negeri dengan pendanaan penuh termasuk biaya kuliah, kost, dan uang saku.',
            'slug': 'penerimaan-beasiswa-studi-ke-luar-negeri-dibuka',
            'image': 'beasiswa-luar.jpg',
            'category': 'Pendidikan',
        },
        {
            'judul': 'Festival Budaya Kampus 2026 Digelar',
            'keterangan': 'Festival Budaya Kampus 2026 berhasil digelar dengan meriah di lapangan kampus utama. Acara ini menampilkan berbagai pertunjukan tari tradisional, musik, serta pameran kuliner khas dari berbagai daerah. Mahasiswa dari berbagai angkatan berpartisipasi dalam merayakan keragaman budaya.',
            'slug': 'festival-budaya-kampus-2026-digelar',
            'image': 'festival-budaya.jpg',
            'category': 'Kegiatan Mahasiswa',
        },
        {
            'judul': 'Workshop Entrepreneurship untuk Mahasiswa',
            'keterangan': 'Workshop entrepreneurship khusus bagi mahasiswa diadiri oleh para praktisi bisnis yang berhasil. Peserta workshop diajarkan tentang cara memulai bisnis, menulis proposal bisnis, dan strategi pemasaran digital. Acara ini bertujuan untuk membekali mahasiswa dengan kewirausahaan sebelum lulus.',
            'slug': 'workshop-entrepreneurship-untuk-mahasiswa',
            'image': 'workshop-wirausaha.jpg',
            'category': 'Kegiatan Mahasiswa',
        },
    ]

    def handle(self, *args, **options):
        created = 0
        skipped = 0

        for item in self.DEMO_NEWS:
            if News.objects.filter(slug=item['slug']).exists():
                skipped += 1
                self.stdout.write(f'  [SKIP] {item["judul"]} (sudah ada)')
                continue

            news = News(
                judul=item['judul'],
                keterangan=item['keterangan'],
                slug=item['slug'],
            )

            image_path = os.path.join(settings.MEDIA_ROOT, 'news', item['image'])
            if os.path.exists(image_path):
                with open(image_path, 'rb') as f:
                    news.images.save(item['image'], File(f), save=False)

            news.save()
            created += 1
            self.stdout.write(f'  [OK] {item["judul"]}')

        self.stdout.write(self.style.SUCCESS(f'\nSelesai: {created} berita baru, {skipped} dilewati (sudah ada).'))
        self.stdout.write(f'Total berita di database: {News.objects.count()}')
