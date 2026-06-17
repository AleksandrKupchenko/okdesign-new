// portfolio.js - Управление портфолио (квадратные карточки)

class PortfolioManager {
    constructor() {
        this.projects = [];
        this.currentProject = null;
        this.projectModal = null;
        this.currentImageIndex = 0;
        this.galleryImages = [];
        this.isModalOpen = false;
        this.isMobile = window.innerWidth <= 768;
        this.init();
    }

    init() {
        this.loadProjects();
        this.bindEvents();
        this.initModal();
        this.detectMobile();
    }

    // Определение мобильного устройства
    detectMobile() {
        this.isMobile = window.innerWidth <= 768;
        
        // Слушаем изменение размера окна
        window.addEventListener('resize', () => {
            const wasMobile = this.isMobile;
            this.isMobile = window.innerWidth <= 768;
            
            // Если изменился режим (мобильный/десктоп), перезагружаем проекты
            if (wasMobile !== this.isMobile) {
                this.updateLayoutForMobile();
            }
        });
    }

    // Обновление лэйаута при изменении размера
    updateLayoutForMobile() {
        console.log(`📱 Режим изменен: ${this.isMobile ? 'Мобильный' : 'Десктоп'}`);
        
        // Здесь можно добавить логику изменения отображения
        // если нужно по-разному показывать на мобильных
    }

    // Инициализация модального окна
    initModal() {
        const modalElement = document.getElementById('projectModal');
        if (modalElement) {
            this.projectModal = new bootstrap.Modal(modalElement, {
                backdrop: true,
                keyboard: true,
                focus: true
            });
            
            // Обработчик события скрытия модального окна
            modalElement.addEventListener('hidden.bs.modal', () => {
                console.log('✅ Модальное окно закрыто');
                this.isModalOpen = false;
                this.cleanupModal();
            });
            
            // Обработчик события открытия модального окна
            modalElement.addEventListener('show.bs.modal', () => {
                console.log('✅ Модальное окно открыто');
                this.isModalOpen = true;
                
                // На мобильных скрываем счетчик для экономии места
                if (this.isMobile && this.galleryImages.length > 0) {
                    const counter = document.querySelector('.modal-nav-counter');
                    if (counter) {
                        counter.style.display = 'none';
                    }
                }
            });
        }
    }

    // Очистка модального окна
    cleanupModal() {
        this.currentProject = null;
        this.currentImageIndex = 0;
        this.galleryImages = [];
        
        // Возвращаем скролл странице
        document.body.style.overflow = '';
        document.body.classList.remove('modal-open');
        
        // Удаляем backdrop элементы
        this.removeAllBackdrops();
    }

    // Удаление всех backdrop элементов
    removeAllBackdrops() {
        const backdrops = document.querySelectorAll('.modal-backdrop');
        backdrops.forEach(backdrop => {
            if (backdrop.parentNode) {
                backdrop.parentNode.removeChild(backdrop);
            }
        });
    }

    // Загрузка всех проектов
    async loadProjects() {
        try {
            const response = await fetch('/api/projects/');
            const data = await response.json();
            
            if (data.success) {
                this.projects = data.projects;
                console.log(`✅ Загружено ${data.count} проектов`);
                
                // Добавляем классы для плавной загрузки изображений
                this.setupImageLoading();
            }
        } catch (error) {
            console.error('❌ Ошибка загрузки проектов:', error);
        }
    }

    // Настройка плавной загрузки изображений
    setupImageLoading() {
        const images = document.querySelectorAll('.project-img-vertical');
        images.forEach(img => {
            // Добавляем класс загрузки
            img.classList.add('loading');
            
            // Когда изображение загружено
            if (img.complete) {
                img.classList.remove('loading');
                img.classList.add('loaded');
            } else {
                img.addEventListener('load', () => {
                    img.classList.remove('loading');
                    img.classList.add('loaded');
                });
                
                // На случай ошибки загрузки
                img.addEventListener('error', () => {
                    img.classList.remove('loading');
                    console.warn(`⚠️ Не удалось загрузить изображение: ${img.src}`);
                });
            }
        });
    }

    // Загрузка деталей проекта
    async loadProjectDetails(slug) {
        try {
            console.log(`📥 Загрузка проекта: ${slug}`);
            
            const response = await fetch(`/api/projects/${slug}/`);
            const data = await response.json();
            
            if (data.success) {
                this.currentProject = data.project;
                this.galleryImages = data.project.gallery_images || [];
                this.currentImageIndex = 0;
                this.displayProjectModal();
            } else {
                throw new Error(data.message || 'Проект не найден');
            }
        } catch (error) {
            console.error('❌ Ошибка загрузки деталей проекта:', error);
            this.showError('Произошла ошибка при загрузке проекта.');
        }
    }

    // Отображение модального окна с проектом
    displayProjectModal() {
        const project = this.currentProject;
        if (!project) return;

        console.log(`🎨 Отображение проекта: ${project.title}`);

        // Обновляем заголовок (скрытый)
        const projectTitle = document.getElementById('projectModalLabel');
        if (projectTitle) {
            projectTitle.textContent = project.title;
            projectTitle.style.display = 'none';
        }

        // Обновляем основное изображение
        this.updateMainImage();

        // Показываем модальное окно
        if (this.projectModal) {
            this.projectModal.show();
        }
    }

    // Обновление главного изображения
    updateMainImage() {
        const mainImageContainer = document.getElementById('projectMainImage');
        if (!mainImageContainer) return;

        mainImageContainer.innerHTML = '';

        let imageUrl = '';
        let imageAlt = '';

        // Если есть изображения в галерее, показываем текущее
        if (this.galleryImages.length > 0 && this.currentImageIndex < this.galleryImages.length) {
            imageUrl = this.galleryImages[this.currentImageIndex].image_url;
            imageAlt = this.galleryImages[this.currentImageIndex].title || `Изображение ${this.currentImageIndex + 1}`;
        }
        // Иначе показываем главное изображение проекта
        else if (this.currentProject && this.currentProject.main_image_url) {
            imageUrl = this.currentProject.main_image_url;
            imageAlt = this.currentProject.title;
        }

        if (imageUrl) {
            const img = document.createElement('img');
            img.src = imageUrl;
            img.alt = imageAlt;
            img.className = 'modal-main-image';
            img.loading = 'lazy';
            
            // Добавляем обработчик для закрытия по клику на изображение (только на мобильных)
            if (this.isMobile) {
                img.addEventListener('click', (e) => {
                    if (e.target === img) {
                        this.projectModal.hide();
                    }
                });
            }
            
            mainImageContainer.appendChild(img);
            
            // Обновляем навигацию
            this.updateNavigation();
        } else {
            mainImageContainer.innerHTML = `
                <div class="modal-image-placeholder">
                    <i class="fas fa-image fa-5x text-muted mb-3"></i>
                    <p class="text-muted">Изображение проекта</p>
                </div>
            `;
        }
    }

    // Обновление навигации (стрелочки)
    updateNavigation() {
        const navContainer = document.getElementById('modalNavigation');
        if (!navContainer) return;

        // Удаляем старую навигацию
        navContainer.innerHTML = '';

        // Если есть больше одного изображения, показываем стрелочки
        if (this.galleryImages.length > 1) {
            const showCounter = !this.isMobile; // На мобильных скрываем счетчик
            
            const navHTML = `
                <div class="modal-navigation">
                    <button class="modal-nav-btn modal-nav-prev" onclick="portfolioManager.prevImage()">
                        <i class="fas fa-chevron-left"></i>
                    </button>
                    ${showCounter ? `
                        <div class="modal-nav-counter">
                            ${this.currentImageIndex + 1} / ${this.galleryImages.length}
                        </div>
                    ` : ''}
                    <button class="modal-nav-btn modal-nav-next" onclick="portfolioManager.nextImage()">
                        <i class="fas fa-chevron-right"></i>
                    </button>
                </div>
            `;
            navContainer.innerHTML = navHTML;
        }
    }

    // Переход к предыдущему изображению
    prevImage() {
        if (this.galleryImages.length === 0) return;
        
        this.currentImageIndex--;
        if (this.currentImageIndex < 0) {
            this.currentImageIndex = this.galleryImages.length - 1;
        }
        
        this.updateMainImage();
    }

    // Переход к следующему изображению
    nextImage() {
        if (this.galleryImages.length === 0) return;
        
        this.currentImageIndex++;
        if (this.currentImageIndex >= this.galleryImages.length) {
            this.currentImageIndex = 0;
        }
        
        this.updateMainImage();
    }

    // Показать ошибку
    showError(message) {
        console.error('❌ Ошибка:', message);
        
        // Простое уведомление
        const notification = document.createElement('div');
        notification.className = 'modal-error-notification';
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: #dc3545;
            color: white;
            padding: 10px 20px;
            border-radius: 5px;
            z-index: 9999;
            animation: fadeIn 0.3s;
            max-width: 90%;
            word-wrap: break-word;
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 3000);
    }

    // Обработка событий
    bindEvents() {
        // Обработка кликов по кнопкам "Смотреть галерею"
        document.addEventListener('click', (e) => {
            const viewBtn = e.target.closest('.view-project-btn');
            if (viewBtn) {
                e.preventDefault();
                e.stopPropagation();
                const slug = viewBtn.dataset.slug;
                if (slug) {
                    this.loadProjectDetails(slug);
                    return;
                }
            }
            
            // Обработка клика по карточке (изображению)
            const projectWrapper = e.target.closest('.project-img-wrapper');
            if (projectWrapper) {
                const projectCard = projectWrapper.closest('.project-card-simple');
                if (projectCard) {
                    e.preventDefault();
                    e.stopPropagation();
                    const slug = projectCard.dataset.slug;
                    if (slug) {
                        this.loadProjectDetails(slug);
                    }
                }
            }
        });

        // Клавиши для навигации в модальном окне
        document.addEventListener('keydown', (e) => {
            if (!this.isModalOpen) return;
            
            if (e.key === 'Escape') {
                this.projectModal.hide();
            } else if (e.key === 'ArrowLeft') {
                this.prevImage();
            } else if (e.key === 'ArrowRight') {
                this.nextImage();
            }
        });

        // Закрытие по клику на backdrop
        const modalElement = document.getElementById('projectModal');
        if (modalElement) {
            modalElement.addEventListener('click', (e) => {
                if (e.target === modalElement) {
                    this.projectModal.hide();
                }
            });
        }

        // Свайпы на мобильных устройствах
        this.setupTouchEvents();
    }

    // Настройка свайпов для мобильных
    setupTouchEvents() {
        let touchStartX = 0;
        let touchEndX = 0;
        
        document.addEventListener('touchstart', (e) => {
            if (this.isModalOpen && this.galleryImages.length > 1) {
                touchStartX = e.changedTouches[0].screenX;
            }
        });
        
        document.addEventListener('touchend', (e) => {
            if (this.isModalOpen && this.galleryImages.length > 1) {
                touchEndX = e.changedTouches[0].screenX;
                this.handleSwipe(touchStartX, touchEndX);
            }
        });
    }

    // Обработка свайпов
    handleSwipe(startX, endX) {
        const swipeThreshold = 50;
        const swipeDistance = endX - startX;
        
        if (Math.abs(swipeDistance) > swipeThreshold) {
            if (swipeDistance > 0) {
                // Свайп вправо - предыдущее фото
                this.prevImage();
            } else {
                // Свайп влево - следующее фото
                this.nextImage();
            }
        }
    }
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Инициализация PortfolioManager...');
    window.portfolioManager = new PortfolioManager();
});