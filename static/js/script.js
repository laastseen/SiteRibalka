// JavaScript для Вологодского Улова

document.addEventListener('DOMContentLoaded', function() {
    // Инициализация карусели
    initCarousel();

    // Инициализация фильтров
    initFilters();

    // Инициализация модальных окон
    initModals();

    // Инициализация плавной прокрутки
    initSmoothScroll();

    // Инициализация дополнительных функций
    initAdditionalFeatures();
});

// Карусель мест
function initCarousel() {
    const carousel = document.getElementById('locationsCarousel');
    if (carousel) {
        // Автоматическая прокрутка каждые 5 секунд
        setInterval(() => {
            const carouselInstance = bootstrap.Carousel.getInstance(carousel);
            if (carouselInstance) {
                carouselInstance.next();
            }
        }, 5000);
    }
}

// Фильтры на странице мест
function initFilters() {
    const filterForm = document.querySelector('form[action="{{ url_for("locations") }}"]');
    if (filterForm) {
        const checkboxes = filterForm.querySelectorAll('input[type="checkbox"]');
        const searchInput = filterForm.querySelector('input[name="search"]');

        // Авто-сабмит при изменении чекбоксов (с задержкой)
        checkboxes.forEach(checkbox => {
            checkbox.addEventListener('change', function() {
                setTimeout(() => {
                    filterForm.submit();
                }, 300);
            });
        });

        // Авто-сабмит при вводе в поиск (с задержкой)
        if (searchInput) {
            let searchTimeout;
            searchInput.addEventListener('input', function() {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => {
                    filterForm.submit();
                }, 500);
            });
        }
    }
}

// Модальные окна
function initModals() {
    // Автоматическое открытие модальных окон с контентом
    const modalButtons = document.querySelectorAll('[data-bs-toggle="modal"]');
    modalButtons.forEach(button => {
        button.addEventListener('click', function() {
            const target = this.getAttribute('data-bs-target');
            const modal = document.querySelector(target);
            if (modal) {
                // Можно добавить дополнительную логику для модальных окон
            }
        });
    });
}

// Плавная прокрутка для якорей
function initSmoothScroll() {
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href !== '#') {
                e.preventDefault();
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            }
        });
    });
}

// Дополнительные функции
function initAdditionalFeatures() {
    // Подсветка активной ссылки в навигации
    highlightActiveNavLink();

    // Динамическое обновление счетчиков
    updateCounters();

    // Обработка изображений
    handleImages();
}

// Подсветка активной ссылки
function highlightActiveNavLink() {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.navbar-nav .nav-link');

    navLinks.forEach(link => {
        const linkPath = link.getAttribute('href');
        if (linkPath && currentPath.startsWith(linkPath) && linkPath !== '/') {
            link.classList.add('active');
        }
    });
}

// Обновление счетчиков (пример)
function updateCounters() {
    // Можно добавить динамическое обновление счетчиков через AJAX
    const counters = document.querySelectorAll('.counter');
    counters.forEach(counter => {
        const target = parseInt(counter.getAttribute('data-target'));
        animateCounter(counter, target);
    });
}

// Анимация счетчика
function animateCounter(element, target) {
    let current = 0;
    const increment = target / 100;
    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            element.textContent = target;
            clearInterval(timer);
        } else {
            element.textContent = Math.floor(current);
        }
    }, 20);
}

// Обработка изображений
function handleImages() {
    // Ленивая загрузка изображений
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.getAttribute('data-src');
                img.removeAttribute('data-src');
                imageObserver.unobserve(img);
            }
        });
    });

    images.forEach(img => imageObserver.observe(img));
}

// Функция для показа уведомлений
function showNotification(message, type = 'info') {
    const alertClass = {
        'success': 'alert-success',
        'error': 'alert-danger',
        'warning': 'alert-warning',
        'info': 'alert-info'
    }[type] || 'alert-info';

    const notification = document.createElement('div');
    notification.className = `alert ${alertClass} alert-dismissible fade show position-fixed`;
    notification.style.cssText = `
        top: 20px;
        right: 20px;
        z-index: 1060;
        min-width: 300px;
    `;
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(notification);

    // Автоматическое скрытие через 5 секунд
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 5000);
}

// Функция для подтверждения действий
function confirmAction(message = 'Вы уверены?') {
    return confirm(message);
}

// Функция для форматирования даты
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('ru-RU', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

// Экспорт функций для глобального использования
window.FishingApp = {
    showNotification,
    confirmAction,
    formatDate
};