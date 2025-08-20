document.addEventListener('DOMContentLoaded', function() {
    const navItems = document.querySelectorAll('.settings-nav-item');
    const sections = document.querySelectorAll('.settings-section');
    
    if (navItems.length > 0 && sections.length > 0) {
        navItems.forEach(item => {
            item.addEventListener('click', function(e) {
                e.preventDefault();
                const targetId = this.getAttribute('data-target');
                navItems.forEach(nav => nav.classList.remove('active'));
                this.classList.add('active');
                sections.forEach(section => section.classList.remove('active'));
                document.getElementById(targetId).classList.add('active');
                history.pushState(null, null, `#${targetId}`);
            });
        });
        const hash = window.location.hash.substring(1);
        if (hash) {
            const targetNav = document.querySelector(`.settings-nav-item[data-target="${hash}"]`);
            if (targetNav) {
                targetNav.click();
            }
        }
    }

    const languageOptions = document.querySelectorAll('input[name="language"]');
    const languagePreview = document.getElementById('language-preview');
    
    if (languageOptions.length > 0 && languagePreview) {
        languageOptions.forEach(option => {
            option.addEventListener('change', function() {
                if (this.checked) {
                    const selectedLang = this.value;
                    if (window.MetamindLanguage) {
                        window.MetamindLanguage.setLanguage(selectedLang);
                        const previewLabel = languagePreview.querySelector('.preview-label');
                        const previewContent = languagePreview.querySelector('.preview-content');
                        if (previewLabel && previewContent) {
                            previewLabel.textContent = window.MetamindLanguage.translate('preview');
                            previewContent.textContent = window.MetamindLanguage.translate('welcome');
                        }
                        showNotification(
                            window.MetamindLanguage.translate('language_switched'),
                            'success'
                        );
                    }
                }
            });
        });
        if (window.MetamindLanguage) {
            const currentLang = window.MetamindLanguage.getCurrentLanguage();
            const languageInput = document.querySelector(`input[name="language"][value="${currentLang}"]`);
            if (languageInput) {
                languageInput.checked = true;
                languageInput.dispatchEvent(new Event('change'));
            }
        }
    }
    
    const themeOptions = document.querySelectorAll('input[name="theme"]');
    if (themeOptions.length > 0) {
        themeOptions.forEach(option => {
            option.addEventListener('change', function() {
                const theme = this.value;
                window.MetamindTheme.setTheme(theme);
            });
        });
        const savedTheme = localStorage.getItem('theme');
        if (savedTheme) {
            const themeInput = document.querySelector(`input[name="theme"][value="${savedTheme}"]`);
            if (themeInput) {
                themeInput.checked = true;
            }
        } else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
            const systemThemeInput = document.querySelector('input[name="theme"][value="system"]');
            if (systemThemeInput) {
                systemThemeInput.checked = true;
                window.MetamindTheme.setTheme('system');
            }
        }
    }
    
    const profileForm = document.querySelector('#profile-section form');
    if (profileForm) {
        profileForm.addEventListener('submit', function(e) {
            const usernameInput = document.getElementById('username');
            if (!usernameInput.value.trim()) {
                e.preventDefault();
                showNotification('用户名不能为空', 'error');
                usernameInput.focus();
            } else {
                const submitBtn = this.querySelector('button[type="submit"]');
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 提交中...';
                submitBtn.disabled = true;
            }
        });
    }
    
    const preferencesForm = document.querySelector('#preferences-section form');
    if (preferencesForm) {
        preferencesForm.addEventListener('submit', function(e) {
            const submitBtn = this.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> 提交中...';
            submitBtn.disabled = true;
        });
    }
    
    const showApiKeyBtn = document.querySelector('.api-key-display .btn-icon[title="显示API密钥"]');
    const apiKeyInput = document.querySelector('.api-key-display input');
    
    if (showApiKeyBtn && apiKeyInput) {
        showApiKeyBtn.addEventListener('click', function() {
            const isHidden = apiKeyInput.value.includes('•');
            
            if (isHidden) {
                apiKeyInput.value = 'sk_test_example_api_key_12345';
                this.innerHTML = '<i class="fas fa-eye-slash"></i>';
                this.title = '隐藏API密钥';
            } else {
                apiKeyInput.value = '••••••••••••••••••••••••••••••';
                this.innerHTML = '<i class="fas fa-eye"></i>';
                this.title = '显示API密钥';
            }
        });
    }
    
    const copyApiKeyBtn = document.querySelector('.api-key-display .btn-icon[title="复制API密钥"]');
    
    if (copyApiKeyBtn && apiKeyInput) {
        copyApiKeyBtn.addEventListener('click', function() {
            if (apiKeyInput.value.includes('•')) {
                showApiKeyBtn.click();
            }
            apiKeyInput.select();
            document.execCommand('copy');
            this.innerHTML = '<i class="fas fa-check"></i>';
            showNotification('API密钥已复制到剪贴板', 'success');
            
            setTimeout(() => {
                this.innerHTML = '<i class="fas fa-copy"></i>';
            }, 2000);
        });
    }

    const flashMessages = document.querySelectorAll('.flash-message');
    if (flashMessages.length > 0) {
        flashMessages.forEach(message => {
            setTimeout(() => {
                message.classList.add('fade-out');
                setTimeout(() => {
                    message.remove();
                }, 500);
            }, 5000);
            const closeBtn = message.querySelector('.close-btn');
            if (closeBtn) {
                closeBtn.addEventListener('click', () => {
                    message.classList.add('fade-out');
                    setTimeout(() => {
                        message.remove();
                    }, 500);
                });
            }
        });
    }
    
    const avatarBtn = document.getElementById('avatar-btn');
    const avatarDropdown = document.getElementById('avatar-dropdown');
    
    if (avatarBtn && avatarDropdown) {
        avatarBtn.addEventListener('click', function(e) {
            e.stopPropagation();
            avatarDropdown.classList.toggle('show');
        });
        document.addEventListener('click', function() {
            if (avatarDropdown.classList.contains('show')) {
                avatarDropdown.classList.remove('show');
            }
        });
    }
    
    function showNotification(message, type = 'info') {
        const flashMessages = document.querySelector('.flash-messages');
        if (!flashMessages) {
            const mainContent = document.querySelector('.main-content');
            const newFlashMessages = document.createElement('div');
            newFlashMessages.className = 'flash-messages';
            mainContent.insertBefore(newFlashMessages, mainContent.firstChild);
        }
        const flashMessagesContainer = document.querySelector('.flash-messages');
        const notification = document.createElement('div');
        notification.className = `flash-message ${type}`;
        let icon = '';
        if (type === 'success') {
            icon = '<i class="fas fa-check-circle"></i>';
        } else if (type === 'error') {
            icon = '<i class="fas fa-exclamation-circle"></i>';
        } else if (type === 'warning') {
            icon = '<i class="fas fa-exclamation-triangle"></i>';
        } else {
            icon = '<i class="fas fa-info-circle"></i>';
        }
        notification.innerHTML = `
            <span class="message-text">${icon} ${message}</span>
            <button class="close-btn">&times;</button>
        `;
        flashMessagesContainer.appendChild(notification);
        setTimeout(() => {
            notification.classList.add('fade-out');
            setTimeout(() => {
                notification.remove();
            }, 500);
        }, 5000);
        const closeBtn = notification.querySelector('.close-btn');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                notification.classList.add('fade-out');
                setTimeout(() => {
                    notification.remove();
                }, 500);
            });
        }
    }
});
