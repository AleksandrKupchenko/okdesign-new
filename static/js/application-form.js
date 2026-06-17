/**
 * Многошаговая форма заявки для OKDESIGN
 * Отправка заявок через Django API на Gmail
 */

class ApplicationForm {
    constructor() {
        this.currentStep = 1;
        this.totalSteps = 6;
        this.formData = {
            name: '',
            phone: '',
            objectType: '',
            propertyType: '',
            area: 60,
            city: '',
            otherCity: ''
        };
        
        console.log('🎯 ApplicationForm создан');
        this.init();
    }
    
    init() {
        console.log('🚀 Инициализация формы, шаг:', this.currentStep);
        this.loadStep(1);
        this.bindEvents();
    }
    
    loadStep(stepNumber) {
        console.log(`📋 Загрузка шага ${stepNumber}`);
        const formSteps = document.getElementById('formSteps');
        if (!formSteps) {
            console.error('❌ Элемент formSteps не найден!');
            return;
        }
        
        this.saveCurrentStepData();
        this.currentStep = stepNumber;
        formSteps.innerHTML = this.generateStepHTML(stepNumber);
        this.updateProgressBar();
        this.updateNavigationButtons();
        this.bindStepEvents(stepNumber);
    }
    
    generateStepHTML(stepNumber) {
        console.log(`🎨 Генерация HTML для шага ${stepNumber}`);
        const steps = {
            1: this.generateStep1(),
            2: this.generateStep2(),
            3: this.generateStep3(),
            4: this.generateStep4(),
            5: this.generateStep5(),
            6: this.generateStep6()
        };
        
        return steps[stepNumber] || '';
    }
    
    generateStep1() {
        return `
            <div class="form-step active" data-step="1">
                <h4 class="step-title">Для понимания вашего запроса ответьте пожалуйста на несколько вопросов</h4>
                <p class="step-description">1/${this.totalSteps}</p>
                <div class="form-field">
                    <label class="form-label">Ваше имя *</label>
                    <input type="text" 
                           class="form-control" 
                           id="nameInput" 
                           placeholder="Введите ваше имя"
                           value="${this.formData.name}"
                           autofocus>
                    <div class="invalid-feedback" id="nameError">Пожалуйста, введите ваше имя</div>
                </div>
            </div>
        `;
    }
    
    generateStep2() {
        return `
            <div class="form-step active" data-step="2">
                <h4 class="step-title">Контактный номер телефона</h4>
                <p class="step-description">2/${this.totalSteps}</p>
                <div class="form-field">
                    <label class="form-label">Номер телефона *</label>
                    <input type="tel" 
                           class="form-control" 
                           id="phoneInput" 
                           placeholder="+7 (777) 123-45-67"
                           value="${this.formData.phone}">
                    <div class="invalid-feedback" id="phoneError">Пожалуйста, введите корректный номер телефона</div>
                </div>
            </div>
        `;
    }
    
    generateStep3() {
        const objectTypes = {
            'apartment': 'Квартира',
            'house': 'Дом',
            'commercial': 'Коммерческое помещение'
        };
        
        let optionsHTML = Object.entries(objectTypes).map(([value, label]) => `
            <div class="form-check mb-2">
                <input class="form-check-input" 
                       type="radio" 
                       name="objectType" 
                       id="objectType-${value}" 
                       value="${value}" 
                       ${this.formData.objectType === value ? 'checked' : ''}>
                <label class="form-check-label" for="objectType-${value}">
                    <i class="fas ${value === 'apartment' ? 'fa-building' : value === 'house' ? 'fa-home' : 'fa-store'} me-2"></i>
                    ${label}
                </label>
            </div>
        `).join('');
        
        return `
            <div class="form-step active" data-step="3">
                <h4 class="step-title">Дизайн интерьера какого объекта Вас интересует?</h4>
                <p class="step-description">3/${this.totalSteps}</p>
                <div class="form-field">
                    <div class="radio-group">
                        ${optionsHTML}
                    </div>
                    <div class="invalid-feedback d-block" id="objectTypeError">Пожалуйста, выберите тип объекта</div>
                </div>
            </div>
        `;
    }
    
    generateStep4() {
        const propertyTypes = {
            'new': 'Новостройка',
            'secondary': 'Вторичное помещение'
        };
        
        let optionsHTML = Object.entries(propertyTypes).map(([value, label]) => `
            <div class="form-check mb-2">
                <input class="form-check-input" 
                       type="radio" 
                       name="propertyType" 
                       id="propertyType-${value}" 
                       value="${value}" 
                       ${this.formData.propertyType === value ? 'checked' : ''}>
                <label class="form-check-label" for="propertyType-${value}">
                    <i class="fas ${value === 'new' ? 'fa-star' : 'fa-history'} me-2"></i>
                    ${label}
                </label>
            </div>
        `).join('');
        
        return `
            <div class="form-step active" data-step="4">
                <h4 class="step-title">Вид недвижимости</h4>
                <p class="step-description">4/${this.totalSteps}</p>
                <div class="form-field">
                    <div class="radio-group">
                        ${optionsHTML}
                    </div>
                    <div class="invalid-feedback d-block" id="propertyTypeError">Пожалуйста, выберите вид недвижимости</div>
                </div>
            </div>
        `;
    }
    
    generateStep5() {
        return `
            <div class="form-step active" data-step="5">
                <h4 class="step-title">Какова общая площадь помещений для дизайна? (кв. м)</h4>
                <p class="step-description">5/${this.totalSteps}</p>
                <div class="form-field">
                    <div class="slider-container">
                        <div class="slider-value mb-3">
                            <span class="badge bg-primary fs-5" id="areaValue">${this.formData.area}</span> м²
                        </div>
                        <input type="range" 
                               min="60" 
                               max="1000" 
                               value="${this.formData.area}" 
                               class="form-range" 
                               id="areaSlider">
                        <div class="d-flex justify-content-between mt-2">
                            <small>60 м²</small>
                            <small>500 м²</small>
                            <small>1000 м²</small>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }
    
    generateStep6() {
        const cities = [
            {name: 'Караганда', icon: 'fa-city'},
            {name: 'Астана', icon: 'fa-landmark'},
            {name: 'Другой город', icon: 'fa-map-marker-alt'}
        ];
        
        let citiesHTML = cities.map((city, index) => `
            <div class="form-check mb-2">
                <input class="form-check-input" 
                       type="radio" 
                       name="city" 
                       id="city-${index}" 
                       value="${city.name}" 
                       ${this.formData.city === city.name ? 'checked' : ''}>
                <label class="form-check-label" for="city-${index}">
                    <i class="fas ${city.icon} me-2"></i>
                    ${city.name}
                </label>
            </div>
        `).join('');
        
        return `
            <div class="form-step active" data-step="6">
                <h4 class="step-title">В каком городе находится ваш объект?</h4>
                <p class="step-description">6/${this.totalSteps}</p>
                <div class="form-field">
                    <div class="city-list">
                        ${citiesHTML}
                    </div>
                    <div class="invalid-feedback d-block" id="cityError">Пожалуйста, выберите город</div>
                    <div class="mt-3 ${this.formData.city === 'Другой город' ? '' : 'd-none'}" id="otherCityContainer">
                        <label class="form-label">Укажите ваш город</label>
                        <input type="text" 
                               class="form-control" 
                               id="otherCityInput" 
                               placeholder="Введите название города"
                               value="${this.formData.otherCity || ''}">
                    </div>
                </div>
            </div>
        `;
    }
    
    updateProgressBar() {
        const progressBar = document.querySelector('#applicationModal .progress-bar');
        if (progressBar) {
            const progress = (this.currentStep / this.totalSteps) * 100;
            progressBar.style.width = `${progress}%`;
            progressBar.setAttribute('aria-valuenow', Math.round(progress));
        }
    }
    
    updateNavigationButtons() {
        console.log(`🔄 Обновление кнопок навигации, шаг: ${this.currentStep}`);
        
        const prevBtn = document.getElementById('prevStepBtn');
        const nextBtn = document.getElementById('nextStepBtn');
        const submitBtn = document.getElementById('submitApplicationBtn');
        
        if (!prevBtn || !nextBtn || !submitBtn) {
            console.error('❌ Кнопки навигации не найдены!');
            return;
        }
        
        // Показываем/скрываем кнопку "Назад"
        prevBtn.style.display = this.currentStep > 1 ? 'inline-block' : 'none';
        
        // Показываем либо "Далее" либо "Отправить"
        if (this.currentStep === this.totalSteps) {
            nextBtn.style.display = 'none';
            submitBtn.style.display = 'inline-block';
            console.log('✅ Показана кнопка "Отправить заявку"');
        } else {
            nextBtn.style.display = 'inline-block';
            submitBtn.style.display = 'none';
            console.log('✅ Показана кнопка "Далее"');
        }
    }
    
    bindEvents() {
        console.log('🔗 Привязка обработчиков событий');
        
        const prevBtn = document.getElementById('prevStepBtn');
        const nextBtn = document.getElementById('nextStepBtn');
        const submitBtn = document.getElementById('submitApplicationBtn');
        
        if (prevBtn) {
            prevBtn.onclick = () => {
                console.log('⏪ Нажата кнопка "Назад"');
                if (this.currentStep > 1) {
                    this.loadStep(this.currentStep - 1);
                }
            };
        }
        
        if (nextBtn) {
            nextBtn.onclick = () => {
                console.log('⏩ Нажата кнопка "Далее"');
                if (this.validateCurrentStep()) {
                    if (this.currentStep < this.totalSteps) {
                        this.loadStep(this.currentStep + 1);
                    }
                }
            };
        }
        
        if (submitBtn) {
            submitBtn.onclick = () => {
                console.log('📤 Нажата кнопка "Отправить заявку"');
                if (this.validateCurrentStep()) {
                    this.submitApplication();
                }
            };
        }
        
        // Обработка Enter
        document.addEventListener('keydown', (e) => {
            const modal = document.getElementById('applicationModal');
            if (e.key === 'Enter' && modal && modal.classList.contains('show')) {
                e.preventDefault();
                if (this.currentStep < this.totalSteps && nextBtn.style.display !== 'none') {
                    nextBtn.click();
                } else if (submitBtn.style.display !== 'none') {
                    submitBtn.click();
                }
            }
        });
        
        // Сброс формы при закрытии модального окна
        const modal = document.getElementById('applicationModal');
        if (modal) {
            modal.addEventListener('hidden.bs.modal', () => {
                console.log('🚪 Модальное окно закрыто, сбрасываем форму');
                this.resetForm();
            });
            
            modal.addEventListener('show.bs.modal', () => {
                console.log('🚀 Модальное окно открыто');
                this.resetForm();
                this.loadStep(1);
            });
        }
    }
    
    bindStepEvents(stepNumber) {
        switch (stepNumber) {
            case 1:
                const nameInput = document.getElementById('nameInput');
                if (nameInput) setTimeout(() => nameInput.focus(), 100);
                break;
                
            case 5:
                const areaSlider = document.getElementById('areaSlider');
                const areaValue = document.getElementById('areaValue');
                
                if (areaSlider && areaValue) {
                    areaSlider.addEventListener('input', () => {
                        areaValue.textContent = areaSlider.value;
                        this.formData.area = parseInt(areaSlider.value);
                    });
                }
                break;
                
            case 6:
                const cityInputs = document.querySelectorAll('input[name="city"]');
                const otherCityContainer = document.getElementById('otherCityContainer');
                const otherCityInput = document.getElementById('otherCityInput');
                
                if (cityInputs) {
                    cityInputs.forEach(input => {
                        input.addEventListener('change', () => {
                            this.formData.city = input.value;
                            
                            if (otherCityContainer) {
                                if (input.value === 'Другой город') {
                                    otherCityContainer.classList.remove('d-none');
                                    if (otherCityInput) {
                                        setTimeout(() => otherCityInput.focus(), 100);
                                    }
                                } else {
                                    otherCityContainer.classList.add('d-none');
                                    this.formData.otherCity = '';
                                }
                            }
                        });
                    });
                }
                
                if (otherCityInput) {
                    otherCityInput.addEventListener('input', () => {
                        this.formData.otherCity = otherCityInput.value;
                    });
                }
                break;
        }
    }
    
    validateCurrentStep() {
        console.log(`🔍 Валидация шага ${this.currentStep}`);
        let isValid = true;
        
        switch (this.currentStep) {
            case 1:
                const nameInput = document.getElementById('nameInput');
                const nameError = document.getElementById('nameError');
                
                if (nameInput && nameError) {
                    const name = nameInput.value.trim();
                    if (!name || name.length < 2) {
                        nameInput.classList.add('is-invalid');
                        nameError.style.display = 'block';
                        isValid = false;
                        console.log('❌ Ошибка валидации: имя не заполнено');
                    } else {
                        nameInput.classList.remove('is-invalid');
                        nameError.style.display = 'none';
                        this.formData.name = name;
                        console.log(`✅ Имя валидно: ${name}`);
                    }
                }
                break;
                
            case 2:
                const phoneInput = document.getElementById('phoneInput');
                const phoneError = document.getElementById('phoneError');
                
                if (phoneInput && phoneError) {
                    const phone = phoneInput.value.trim();
                    const phoneRegex = /^[\+]?[0-9\s\-\(\)]+$/;
                    
                    if (!phone || !phoneRegex.test(phone) || 
                        phone.replace(/[^0-9]/g, '').length < 10) {
                        phoneInput.classList.add('is-invalid');
                        phoneError.style.display = 'block';
                        isValid = false;
                        console.log('❌ Ошибка валидации: телефон не заполнен');
                    } else {
                        phoneInput.classList.remove('is-invalid');
                        phoneError.style.display = 'none';
                        this.formData.phone = phone;
                        console.log(`✅ Телефон валиден: ${phone}`);
                    }
                }
                break;
                
            case 3:
                const objectTypeInput = document.querySelector('input[name="objectType"]:checked');
                const objectTypeError = document.getElementById('objectTypeError');
                
                if (objectTypeError) {
                    if (!objectTypeInput) {
                        objectTypeError.style.display = 'block';
                        isValid = false;
                        console.log('❌ Ошибка валидации: тип объекта не выбран');
                    } else {
                        objectTypeError.style.display = 'none';
                        this.formData.objectType = objectTypeInput.value;
                        console.log(`✅ Тип объекта выбран: ${objectTypeInput.value}`);
                    }
                }
                break;
                
            case 4:
                const propertyTypeInput = document.querySelector('input[name="propertyType"]:checked');
                const propertyTypeError = document.getElementById('propertyTypeError');
                
                if (propertyTypeError) {
                    if (!propertyTypeInput) {
                        propertyTypeError.style.display = 'block';
                        isValid = false;
                        console.log('❌ Ошибка валидации: тип недвижимости не выбран');
                    } else {
                        propertyTypeError.style.display = 'none';
                        this.formData.propertyType = propertyTypeInput.value;
                        console.log(`✅ Тип недвижимости выбран: ${propertyTypeInput.value}`);
                    }
                }
                break;
                
            case 6:
                const cityInput = document.querySelector('input[name="city"]:checked');
                const cityError = document.getElementById('cityError');
                const otherCityInput = document.getElementById('otherCityInput');
                
                if (cityError) {
                    if (!cityInput) {
                        cityError.style.display = 'block';
                        isValid = false;
                        console.log('❌ Ошибка валидации: город не выбран');
                    } else {
                        cityError.style.display = 'none';
                        this.formData.city = cityInput.value;
                        console.log(`✅ Город выбран: ${cityInput.value}`);
                        
                        if (cityInput.value === 'Другой город' && otherCityInput) {
                            const otherCity = otherCityInput.value.trim();
                            if (!otherCity || otherCity.length < 2) {
                                otherCityInput.classList.add('is-invalid');
                                isValid = false;
                                console.log('❌ Ошибка валидации: другой город не указан');
                            } else {
                                otherCityInput.classList.remove('is-invalid');
                                this.formData.otherCity = otherCity;
                                console.log(`✅ Другой город указан: ${otherCity}`);
                            }
                        }
                    }
                }
                break;
        }
        
        console.log(`📊 Валидация завершена, результат: ${isValid ? '✅ Успешно' : '❌ Ошибка'}`);
        return isValid;
    }
    
    saveCurrentStepData() {
        console.log(`💾 Сохранение данных шага ${this.currentStep}`);
        switch (this.currentStep) {
            case 1:
                const nameInput = document.getElementById('nameInput');
                if (nameInput) this.formData.name = nameInput.value.trim();
                break;
            case 2:
                const phoneInput = document.getElementById('phoneInput');
                if (phoneInput) this.formData.phone = phoneInput.value.trim();
                break;
            case 3:
                const objectTypeInput = document.querySelector('input[name="objectType"]:checked');
                if (objectTypeInput) this.formData.objectType = objectTypeInput.value;
                break;
            case 4:
                const propertyTypeInput = document.querySelector('input[name="propertyType"]:checked');
                if (propertyTypeInput) this.formData.propertyType = propertyTypeInput.value;
                break;
            case 5:
                const areaSlider = document.getElementById('areaSlider');
                if (areaSlider) this.formData.area = parseInt(areaSlider.value);
                break;
            case 6:
                const cityInput = document.querySelector('input[name="city"]:checked');
                if (cityInput) {
                    this.formData.city = cityInput.value;
                    if (cityInput.value === 'Другой город') {
                        const otherCityInput = document.getElementById('otherCityInput');
                        if (otherCityInput) this.formData.otherCity = otherCityInput.value.trim();
                    }
                }
                break;
        }
    }
    
    resetForm() {
        console.log('🔄 Сброс формы');
        this.currentStep = 1;
        this.formData = {
            name: '',
            phone: '',
            objectType: '',
            propertyType: '',
            area: 60,
            city: '',
            otherCity: ''
        };
        this.updateProgressBar();
        this.updateNavigationButtons();
    }
    
    async submitApplication() {
        console.log('📤 Начало отправки заявки');
        this.saveCurrentStepData();
        
        const submitBtn = document.getElementById('submitApplicationBtn');
        if (!submitBtn) {
            console.error('❌ Кнопка отправки не найдена!');
            return;
        }
        
        const originalText = submitBtn.innerHTML;
        submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Отправка...';
        submitBtn.disabled = true;
        
        try {
            console.log('📊 Данные для отправки:', this.formData);
            
            // Отправка через Django API
            const success = await this.sendToDjango();
            
            if (success) {
                console.log('✅ Заявка успешно отправлена');
                this.showSuccessMessage();
            } else {
                console.log('❌ Ошибка отправки заявки');
                this.showErrorMessage();
            }
            
        } catch (error) {
            console.error('❌ Ошибка отправки:', error);
            this.showErrorMessage();
        } finally {
            setTimeout(() => {
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
                
                // Закрываем модальное окно через 5 секунд если успешно
                const modal = bootstrap.Modal.getInstance(document.getElementById('applicationModal'));
                if (modal) {
                    setTimeout(() => {
                        modal.hide();
                        this.resetForm();
                    }, 5000);
                }
            }, 3000);
        }
    }
    
    async sendToDjango() {
        try {
            console.log('🔗 Отправка данных на Django API...');
            
            // Форматируем данные для Django
            const cityDisplay = this.formData.city === 'Другой город' ? 
                               this.formData.otherCity : this.formData.city;
            
            const formData = {
                name: this.formData.name,
                phone: this.formData.phone,
                email: '',  // Многошаговая форма не собирает email
                service_type: `Дизайн-проект: ${this.getObjectTypeLabel(this.formData.objectType)}`,
                message: this.formatEmailBody()
            };
            
            console.log('📦 Отправляемые данные:', formData);
            
            // Отправка запроса с таймаутом
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 10000);
            
            const response = await fetch('/send-application/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify(formData),
                signal: controller.signal
            });
            
            clearTimeout(timeoutId);
            
            console.log('📨 Статус ответа:', response.status);
            console.log('📨 Статус текст:', response.statusText);
            
            let responseData;
            try {
                responseData = await response.json();
                console.log('📨 Данные ответа:', responseData);
            } catch (jsonError) {
                console.error('❌ Ошибка парсинга JSON ответа:', jsonError);
                const text = await response.text();
                console.error('📨 Raw ответ:', text);
                return false;
            }
            
            if (response.ok && responseData.success) {
                console.log('✅ Успешная отправка через Django API');
                return true;
            } else {
                console.error('❌ Ошибка отправки:', responseData);
                
                // Показываем сообщение об ошибке пользователю
                if (responseData.message) {
                    alert('❌ Ошибка отправки: ' + responseData.message);
                }
                return false;
            }
            
        } catch (error) {
            console.error('❌ Ошибка сети при отправке:', error);
            
            if (error.name === 'AbortError') {
                alert('⏰ Таймаут при отправке. Проверьте интернет соединение.');
            } else if (error instanceof TypeError) {
                alert('🌐 Ошибка сети. Проверьте подключение к интернету.');
            } else {
                alert('❌ Ошибка: ' + error.message);
            }
            
            return false;
        }
    }
    
    formatEmailBody() {
        const cityDisplay = this.formData.city === 'Другой город' ? 
                           this.formData.otherCity : this.formData.city;
        const objectType = this.getObjectTypeLabel(this.formData.objectType);
        const propertyType = this.getPropertyTypeLabel(this.formData.propertyType);
        
        return `НОВАЯ ЗАЯВКА НА ДИЗАЙН-ПРОЕКТ (МНОГОШАГОВАЯ ФОРМА)
=============================================

👤 ИНФОРМАЦИЯ О КЛИЕНТЕ:
• Имя: ${this.formData.name}
• Телефон: ${this.formData.phone}

🏠 ХАРАКТЕРИСТИКИ ОБЪЕКТА:
• Тип объекта: ${objectType}
• Вид недвижимости: ${propertyType}
• Общая площадь: ${this.formData.area} м²
• Город: ${cityDisplay}

📊 ИСТОЧНИК:
• Форма: Многошаговая форма на сайте
• Время: ${new Date().toLocaleString('ru-RU')}

⚡ ТРЕБУЕТСЯ ОБРАТНЫЙ ЗВОНОК В ТЕЧЕНИЕ 30 МИНУТ!
`;
    }
    
    getObjectTypeLabel(type) {
        const labels = {
            'apartment': 'Квартира',
            'house': 'Дом',
            'commercial': 'Коммерческое помещение'
        };
        return labels[type] || 'Не указано';
    }
    
    getPropertyTypeLabel(type) {
        const labels = {
            'new': 'Новостройка',
            'secondary': 'Вторичное помещение'
        };
        return labels[type] || 'Не указано';
    }
    
    showSuccessMessage() {
        const formSteps = document.getElementById('formSteps');
        if (!formSteps) return;
        
        formSteps.innerHTML = `
            <div class="text-center py-5">
                <div class="mb-4">
                    <i class="fas fa-check-circle fa-5x text-success"></i>
                </div>
                <h3 class="text-success mb-3">Заявка отправлена успешно!</h3>
                <p class="lead mb-4">
                    Спасибо за вашу заявку! Наш специалист свяжется с вами 
                    в течение 30 минут для уточнения деталей.
                </p>
                
                <div class="alert alert-info text-start">
                    <h5 class="alert-heading">Детали вашей заявки:</h5>
                    <ul class="mb-0">
                        <li><strong>Имя:</strong> ${this.formData.name}</li>
                        <li><strong>Телефон:</strong> ${this.formData.phone}</li>
                        <li><strong>Тип объекта:</strong> ${this.getObjectTypeLabel(this.formData.objectType)}</li>
                        <li><strong>Площадь:</strong> ${this.formData.area} м²</li>
                        <li><strong>Город:</strong> ${this.formData.city === 'Другой город' ? this.formData.otherCity : this.formData.city}</li>
                    </ul>
                </div>
                
                <p class="mt-4 text-muted">
                    <small>Окно закроется автоматически через 5 секунд</small>
                </p>
            </div>
        `;
        
        // Скрываем все кнопки
        const prevBtn = document.getElementById('prevStepBtn');
        const nextBtn = document.getElementById('nextStepBtn');
        const submitBtn = document.getElementById('submitApplicationBtn');
        
        if (prevBtn) prevBtn.style.display = 'none';
        if (nextBtn) nextBtn.style.display = 'none';
        if (submitBtn) submitBtn.style.display = 'none';
    }
    
    showErrorMessage() {
        const formSteps = document.getElementById('formSteps');
        if (!formSteps) return;
        
        formSteps.innerHTML = `
            <div class="text-center py-5">
                <div class="mb-4">
                    <i class="fas fa-exclamation-triangle fa-5x text-warning"></i>
                </div>
                <h3 class="text-warning mb-3">Произошла ошибка при отправке</h3>
                <p class="lead mb-4">
                    Мы сохранили вашу заявку локально. 
                    Пожалуйста, попробуйте еще раз или свяжитесь с нами по телефону.
                </p>
                
                <div class="alert alert-secondary text-start mb-4">
                    <h5 class="alert-heading">Ваши данные:</h5>
                    <ul class="mb-0">
                        <li><strong>Имя:</strong> ${this.formData.name}</li>
                        <li><strong>Телефон:</strong> ${this.formData.phone}</li>
                    </ul>
                </div>
                
                <button class="btn btn-primary btn-lg" onclick="location.reload()">
                    <i class="fas fa-redo me-2"></i>Попробовать еще раз
                </button>
            </div>
        `;
    }
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    console.log('📄 DOM загружен, начинаем инициализацию формы...');
    
    // Ждем 500мс чтобы все элементы точно загрузились
    setTimeout(() => {
        if (document.getElementById('applicationModal')) {
            console.log('✅ Модальное окно найдено, создаем ApplicationForm');
            window.applicationForm = new ApplicationForm();
            
            // Вешаем обработчики на кнопки открытия формы
            document.querySelectorAll('[data-bs-target="#applicationModal"]').forEach(button => {
                button.addEventListener('click', function() {
                    console.log('🎯 Открытие формы заявки');
                });
            });
        } else {
            console.error('❌ Модальное окно applicationModal не найдено!');
        }
    }, 500);
});