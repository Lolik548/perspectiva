// Плавная прокрутка для навигационных ссылок
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        e.preventDefault();
        const targetId = this.getAttribute('href');
        if (targetId === '#') return;

        const targetElement = document.querySelector(targetId);
        if (targetElement) {
            const headerHeight = document.querySelector('nav').offsetHeight;
            const targetPosition = targetElement.offsetTop - headerHeight;

            window.scrollTo({
                top: targetPosition,
                behavior: 'smooth'
            });

            const navMenu = document.querySelector('.nav-menu');
            if (navMenu && navMenu.classList.contains('active')) {
                navMenu.classList.remove('active');
                mobileMenuBtn.innerHTML = '<i class="fas fa-bars"></i>';
            }
        }
    });
});

// Мобильное меню
const mobileMenuBtn = document.querySelector('.mobile-menu-btn');
const navMenu = document.querySelector('.nav-menu');

if (mobileMenuBtn && navMenu) {
    mobileMenuBtn.addEventListener('click', function() {
        navMenu.classList.toggle('active');
        this.innerHTML = navMenu.classList.contains('active')
            ? '<i class="fas fa-times"></i>'
            : '<i class="fas fa-bars"></i>';
    });
}

// Эффект для навигации при скролле
window.addEventListener('scroll', function() {
    const nav = document.querySelector('nav');
    if (window.scrollY > 100) {
        nav.classList.add('scrolled');
    } else {
        nav.classList.remove('scrolled');
    }
});

/**
 * ЗАГРУЗКА НОВОСТЕЙ
 */
async function loadNews() {
    console.log('🔄 Начинаем загрузку новостей...');

    try {
        const blogGrid = document.getElementById('blog-grid');

        if (!blogGrid) {
            console.error('❌ Элемент blog-grid не найден!');
            return 0;
        }

        console.log('📡 Отправляем запрос к /api/news...');
        const response = await fetch('/api/news');

        console.log('📥 Получен ответ:', response.status, response.statusText);

        if (!response.ok) {
            console.error('❌ Ошибка API:', response.statusText);
            blogGrid.innerHTML = '<p style="grid-column: 1/-1; text-align: center; color: #ff6347;">Ошибка загрузки статей</p>';
            return 0;
        }

        const news = await response.json();
        console.log('📦 Получены данные:', news);

        if (!news || news.length === 0) {
            console.log('⚠️ Нет статей в базе данных');
            blogGrid.innerHTML = '<p style="grid-column: 1/-1; text-align: center; color: #6b7280;">Пока нет опубликованных статей</p>';
            return 0;
        }

        console.log(`✅ Найдено статей: ${news.length}`);
        blogGrid.innerHTML = '';

        news.forEach((item, index) => {
            console.log(`📝 Создаем карточку ${index + 1}:`, item.title);

            const blogCard = document.createElement('div');
            blogCard.className = 'blog-card';

            const date = new Date(item.date);
            const formattedDate = date.toLocaleDateString('ru-RU', {
                day: 'numeric',
                month: 'long',
                year: 'numeric'
            });

            const articleTitle = item.title || 'Статья от ' + formattedDate;
            const articleExcerpt = item.excerpt || 'Краткое описание не предоставлено.';
            const articleType = item.type || 'link';

            if (articleType === 'full') {
                blogCard.innerHTML = `
                    <p class="blog-date">${formattedDate}</p>
                    <h3>${articleTitle}</h3>
                    <p class="blog-excerpt">${articleExcerpt}</p>
                    <button class="read-more open-modal-btn" data-article-id="${item.id}">Читать дальше</button>
                `;
            } else {
                blogCard.innerHTML = `
                    <p class="blog-date">${formattedDate}</p>
                    <h3>${articleTitle}</h3>
                    <p class="blog-excerpt">${articleExcerpt}</p>
                    <a href="${item.url}" target="_blank" class="read-more">Читать дальше</a>
                `;
            }

            blogGrid.appendChild(blogCard);
        });

        console.log('✅ Все карточки созданы');
        setupModalHandlers();

        return news.length;

    } catch (error) {
        console.error('❌ КРИТИЧЕСКАЯ ОШИБКА:', error);
        const blogGrid = document.getElementById('blog-grid');
        if (blogGrid) {
            blogGrid.innerHTML = `<p style="grid-column: 1/-1; text-align: center; color: #ff6347;">Ошибка: ${error.message}</p>`;
        }
        return 0;
    }
}

/**
 * НАСТРОЙКА ОБРАБОТЧИКОВ МОДАЛЬНЫХ ОКОН
 */
function setupModalHandlers() {
    const modalButtons = document.querySelectorAll('.open-modal-btn');
    console.log(`🔘 Найдено кнопок модальных окон: ${modalButtons.length}`);

    modalButtons.forEach(button => {
        button.addEventListener('click', async function() {
            const articleId = parseInt(this.getAttribute('data-article-id'));
            console.log(`📖 Открываем статью ID: ${articleId}`);
            await openArticleModal(articleId);
        });
    });
}

/**
 * ОТКРЫТИЕ МОДАЛЬНОГО ОКНА
 */
async function openArticleModal(articleId) {
    try {
        console.log(`📡 Загружаем статью ID: ${articleId}`);
        const response = await fetch(`/api/article/${articleId}`);

        if (!response.ok) {
            alert('Ошибка загрузки статьи');
            return;
        }

        const article = await response.json();
        console.log('✅ Статья загружена:', article.title);

        const modal = document.createElement('div');
        modal.className = 'article-modal';
        modal.innerHTML = `
            <div class="article-modal-overlay"></div>
            <div class="article-modal-content">
                <button class="article-modal-close">&times;</button>
                <div class="article-modal-header">
                    <p class="article-modal-date">${new Date(article.date).toLocaleDateString('ru-RU', {
                        day: 'numeric',
                        month: 'long',
                        year: 'numeric'
                    })}</p>
                    <h2 class="article-modal-title">${article.title}</h2>
                </div>
                <div class="article-modal-body">
                    ${formatArticleContent(article.content)}
                </div>
            </div>
        `;

        document.body.appendChild(modal);
        document.body.style.overflow = 'hidden';

        setTimeout(() => {
            modal.classList.add('active');
        }, 10);

        const closeBtn = modal.querySelector('.article-modal-close');
        const overlay = modal.querySelector('.article-modal-overlay');

        closeBtn.addEventListener('click', () => closeArticleModal(modal));
        overlay.addEventListener('click', () => closeArticleModal(modal));

        const escHandler = (e) => {
            if (e.key === 'Escape') {
                closeArticleModal(modal);
                document.removeEventListener('keydown', escHandler);
            }
        };
        document.addEventListener('keydown', escHandler);

    } catch (error) {
        console.error('❌ Ошибка загрузки статьи:', error);
        alert('Ошибка загрузки статьи');
    }
}

/**
 * ЗАКРЫТИЕ МОДАЛЬНОГО ОКНА
 */
function closeArticleModal(modal) {
    modal.classList.remove('active');
    setTimeout(() => {
        modal.remove();
        document.body.style.overflow = '';
    }, 300);
}

/**
 * ФОРМАТИРОВАНИЕ СОДЕРЖИМОГО
 */
function formatArticleContent(content) {
    if (!content) return '<p>Содержимое статьи отсутствует.</p>';

    const paragraphs = content.split('\n\n').filter(p => p.trim());
    return paragraphs.map(p => `<p>${p.trim()}</p>`).join('');
}

/**
 * НАСТРОЙКА СЛАЙДЕРА
 */
function setupSlider(articleCount) {
    const blogGrid = document.getElementById('blog-grid');
    const prevBtn = document.getElementById('slider-prev');
    const nextBtn = document.getElementById('slider-next');

    if (!blogGrid || !prevBtn || !nextBtn || articleCount <= 3) {
        if (prevBtn) prevBtn.style.display = 'none';
        if (nextBtn) nextBtn.style.display = 'none';
        return;
    }

    prevBtn.style.display = 'flex';
    nextBtn.style.display = 'flex';

    const firstCard = blogGrid.querySelector('.blog-card');
    if (!firstCard) return;

    const cardWidth = firstCard.offsetWidth;
    const computedStyle = getComputedStyle(blogGrid);
    const gap = parseFloat(computedStyle.gap) || 32;
    const scrollStep = cardWidth + gap;

    const updateNavButtons = () => {
        prevBtn.classList.toggle('disabled', blogGrid.scrollLeft < 5);
        const maxScroll = blogGrid.scrollWidth - blogGrid.clientWidth;
        nextBtn.classList.toggle('disabled', blogGrid.scrollLeft >= maxScroll - 5);
    };

    prevBtn.addEventListener('click', () => {
        if (!prevBtn.classList.contains('disabled')) {
            blogGrid.scrollBy({ left: -scrollStep, behavior: 'smooth' });
        }
    });

    nextBtn.addEventListener('click', () => {
        if (!nextBtn.classList.contains('disabled')) {
            blogGrid.scrollBy({ left: scrollStep, behavior: 'smooth' });
        }
    });

    blogGrid.addEventListener('scroll', updateNavButtons);
    setTimeout(updateNavButtons, 100);
    window.addEventListener('resize', () => setTimeout(updateNavButtons, 50));
}

/**
 * ИНИЦИАЛИЗАЦИЯ ПРИ ЗАГРУЗКЕ СТРАНИЦЫ
 */
document.addEventListener('DOMContentLoaded', async () => {
    console.log('🚀 Страница загружена, запускаем инициализацию...');

    // Загружаем новости
    const articleCount = await loadNews();

    // Настраиваем слайдер
    setupSlider(articleCount);

    // Анимация для статистики
    setTimeout(() => {
        document.querySelectorAll('.stat').forEach((stat, index) => {
            setTimeout(() => {
                stat.classList.add('animate-in');
            }, index * 100);
        });
    }, 500);

    // Анимация для преимуществ
    setTimeout(() => {
        document.querySelectorAll('.feature-item').forEach((item, index) => {
            setTimeout(() => {
                item.classList.add('animate-in');
            }, index * 100);
        });
    }, 700);

    console.log('✅ Инициализация завершена');
});
// Управление темной темой
const themeToggle = document.getElementById('theme-toggle');
const prefersDarkScheme = window.matchMedia('(prefers-color-scheme: dark)');

// Проверяем сохраненную тему или системные предпочтения
const currentTheme = localStorage.getItem('theme') || 
                    (prefersDarkScheme.matches ? 'dark' : 'light');

// Устанавливаем начальную тему
if (currentTheme === 'dark') {
    document.documentElement.setAttribute('data-theme', 'dark');
}

// Переключение темы
if (themeToggle) {
    themeToggle.addEventListener('click', function() {
        const currentTheme = document.documentElement.getAttribute('data-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        
        // Анимация переключения
        this.style.transform = 'scale(0.9)';
        setTimeout(() => {
            this.style.transform = 'scale(1)';
        }, 150);
    });
}

// Слушаем изменения системных предпочтений
prefersDarkScheme.addEventListener('change', (e) => {
    if (!localStorage.getItem('theme')) {
        const newTheme = e.matches ? 'dark' : 'light';
        document.documentElement.setAttribute('data-theme', newTheme);
    }
});