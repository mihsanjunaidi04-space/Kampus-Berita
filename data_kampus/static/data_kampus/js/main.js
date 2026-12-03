/* ========================================
   KAMPUS NEWS - Interactive JavaScript
   ======================================== */

document.addEventListener('DOMContentLoaded', function() {
    initNavbar();
    initBackToTop();
    initReadingProgress();
    initReadingTime();
    initShareButtons();
    initCopyLink();
    initAlerts();
    initImagePreview();
    initSlugGenerator();
});

/* ========================================
   Navbar Scroll Effect
   ======================================== */
function initNavbar() {
    const navbar = document.getElementById('mainNavbar');
    if (!navbar) return;

    window.addEventListener('scroll', function() {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });
}

/* ========================================
   Back to Top Button
   ======================================== */
function initBackToTop() {
    const backToTop = document.getElementById('backToTop');
    if (!backToTop) return;

    window.addEventListener('scroll', function() {
        if (window.scrollY > 300) {
            backToTop.classList.add('visible');
        } else {
            backToTop.classList.remove('visible');
        }
    });

    backToTop.addEventListener('click', function() {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

/* ========================================
   Reading Progress Bar
   ======================================== */
function initReadingProgress() {
    const progress = document.querySelector('.reading-progress');
    if (!progress) return;

    window.addEventListener('scroll', function() {
        const winScroll = document.body.scrollTop || document.documentElement.scrollTop;
        const height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        const scrolled = (winScroll / height) * 100;
        progress.style.width = scrolled + '%';
    });
}

/* ========================================
   Reading Time Calculation (Display)
   ======================================== */
function initReadingTime() {
    // Reading time is already calculated in views, but we can enhance display
    const readingElements = document.querySelectorAll('.card-reading-time, .featured-reading, .article-meta-item');
    readingElements.forEach(function(el) {
        // Animate the reading time number on load
        el.style.opacity = '0';
        el.style.transform = 'translateY(10px)';
        setTimeout(() => {
            el.style.transition = 'all 0.5s ease';
            el.style.opacity = '1';
            el.style.transform = 'translateY(0)';
        }, 100);
    });
}

/* ========================================
   Share Buttons
   ======================================== */
function initShareButtons() {
    // Share buttons are handled by inline onclick handlers
    // This function can be extended for analytics tracking
}

function shareSocial(platform) {
    const url = encodeURIComponent(window.location.href);
    const title = encodeURIComponent(document.title);
    let shareUrl = '';

    switch (platform) {
        case 'facebook':
            shareUrl = `https://www.facebook.com/sharer/sharer.php?u=${url}`;
            break;
        case 'twitter':
            shareUrl = `https://twitter.com/intent/tweet?url=${url}&text=${title}`;
            break;
        case 'whatsapp':
            shareUrl = `https://wa.me/?text=${title}%20${url}`;
            break;
        default:
            shareUrl = url;
    }

    window.open(shareUrl, '_blank', 'width=600,height=400');
    return false;
}

function copyLink() {
    const url = window.location.href;
    navigator.clipboard.writeText(url).then(function() {
        showToast('Salin tautan berhasil!', 'success');
    }, function() {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = url;
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        showToast('Salin tautan berhasil!', 'success');
    });
    return false;
}

/* ========================================
   Toast Notifications
   ======================================== */
function showToast(message, type = 'info') {
    // Remove existing toast
    const existing = document.querySelector('.toast-notification');
    if (existing) existing.remove();

    const toast = document.createElement('div');
    toast.className = `toast-notification toast-${type}`;
    toast.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'} me-2"></i>
        ${message}
    `;

    Object.assign(toast.style, {
        position: 'fixed',
        top: '100px',
        right: '20px',
        padding: '1rem 1.5rem',
        borderRadius: '0.5rem',
        color: '#fff',
        fontWeight: '600',
        fontSize: '0.9375rem',
        zIndex: '2000',
        boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)',
        transform: 'translateX(120%)',
        transition: 'transform 0.3s ease',
        maxWidth: '350px'
    });

    const colors = {
        success: '#10b981',
        error: '#ef4444',
        info: '#3b82f6'
    };
    toast.style.backgroundColor = colors[type] || colors.info;

    document.body.appendChild(toast);

    setTimeout(() => {
        toast.style.transform = 'translateX(0)';
    }, 100);

    setTimeout(() => {
        toast.style.transform = 'translateX(120%)';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

/* ========================================
   Auto-dismiss Alerts
   ======================================== */
function initAlerts() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s ease';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 5000);
    });
}

/* ========================================
   Image Preview for Forms
   ======================================== */
function initImagePreview() {
    const imageInput = document.getElementById('id_images');
    const previewContainer = document.querySelector('.image-preview-container');
    const previewImg = document.querySelector('.image-preview-container img');

    if (!imageInput || !previewContainer) return;

    imageInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            // Validate file size (5 MB)
            const maxSize = 5 * 1024 * 1024;
            if (file.size > maxSize) {
                showToast('Ukuran file maksimal 5 MB.', 'error');
                imageInput.value = '';
                previewContainer.style.display = 'none';
                return;
            }

            // Validate file type
            if (!file.type.startsWith('image/')) {
                showToast='File harus berupa gambar.';
                imageInput.value = '';
                previewContainer.style.display = 'none';
                return;
            }

            const reader = new FileReader();
            reader.onload = function(ev) {
                previewImg.src = ev.target.result;
                previewContainer.style.display = 'block';
            };
            reader.readAsDataURL(file);
        } else {
            previewContainer.style.display = 'none';
        }
    });
}

/* ========================================
   Slug Auto-generator
   ======================================== */
function initSlugGenerator() {
    const judulInput = document.getElementById('id_judul');
    const slugInput = document.getElementById('id_slug');

    if (!judulInput || !slugInput) return;

    judulInput.addEventListener('input', function() {
        // Only auto-generate if slug is empty or matches current title-based slug
        if (!slugInput.value || slugInput.dataset.autoGenerated === 'true') {
            const text = this.value.toLowerCase().trim();
            const slug = text
                .replace(/[^\w\s-]/g, '')
                .replace(/[\s_-]+/g, '-')
                .replace(/^-+|-+$/g, '');
            slugInput.value = slug;
            slugInput.dataset.autoGenerated = 'true';
        }
    });

    // Mark slug as user-edited when they manually change it
    slugInput.addEventListener('input', function() {
        this.dataset.autoGenerated = 'false';
    });
}

/* ========================================
   Form Validation Enhancement
   ======================================== */
const forms = document.querySelectorAll('form[novalidate]');
forms.forEach(function(form) {
    form.addEventListener('submit', function(e) {
        if (!form.checkValidity()) {
            e.preventDefault();
            e.stopPropagation();
        }
        form.classList.add('was-validated');
    });
});

/* ========================================
   Confirm Delete
   ======================================== */
const deleteForms = document.querySelectorAll('form[action*="/hapus/"]');
deleteForms.forEach(function(form) {
    form.addEventListener('submit', function(e) {
        if (!confirm('Yakin ingin menghapus berita ini? Tindakan tidak dapat diurungkan.')) {
            e.preventDefault();
        }
    });
});

/* ========================================
   Smooth Scroll for Anchor Links
   ======================================== */
document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
    anchor.addEventListener('click', function(e) {
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            e.preventDefault();
            target.scrollIntoView({ behavior: 'smooth' });
        }
    });
});
