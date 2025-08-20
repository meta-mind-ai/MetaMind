window.MetamindLanguage = (function() {
    'use strict';

    const languages = {
        'zh-CN': {
            name: '简体中文',
            flag: '🇨🇳',
            translations: {

                'welcome': '欢迎使用 Metamind',
                'settings': '设置',
                'logout': '退出登录',
                'save': '保存更改',
                'cancel': '取消',
                'confirm': '确认',
                'loading': '加载中...',
                'success': '操作成功',
                'error': '操作失败',
                
                'create_scene_title': '创建场景 - Metamind',
                'edit_scene_title': '编辑场景 - Metamind',
                'create_your_scene': '创建您的场景',
                'define_your_scene_desc': '定义您的专属场景，设置标签和描述',
                'edit_your_scene': '编辑您的场景',
                'update_scene_info_desc': '更新场景信息，更改标签和描述',
                'scene_name': '场景名称',
                'scene_name_placeholder': '例如：科学顾问、历史专家',
                'tags': '标签',
                'tags_placeholder': '用逗号分隔，例如：科学,教育,物理',
                'description': '描述',
                'description_placeholder': '您的场景会如何介绍自己？',
                'reply_example': '回复示例',
                'reply_example_placeholder': '例如：您好，我是您的科学顾问，可以回答您关于物理学的任何问题。',
                'create_scene_button': '创建场景',
                'save_changes': '保存更改',
                
                'create_scene': '创建场景',
                'search_scenes': '搜索场景...',
                'no_scenes_yet': '您还没有创建任何场景',
                'click_create_to_start': '点击"创建场景"按钮开始',
                'select_scene_or_create': '选择一个场景开始聊天，或者创建一个新场景',
                'create_scene_desc': '定义您的专属场景，设置标签和描述',
                'smart_chat': '智能对话',
                'smart_chat_desc': '与AI进行自然、流畅的对话交流',
                'multi_scene_management': '多场景管理',
                'multi_scene_management_desc': '创建和管理多个不同主题的场景',

                'login_to_metamind': '登录到 Metamind',
                'enter_username_to_continue': '请输入您的用户名以继续',
                'enter_username': '请输入用户名',
                'login': '登录',

                'help_personalize_experience': '帮助我们个性化您的体验。您可以稍后更改这些设置。',
                'technical_desc': '我编写代码或开发软件',
                'non_technical_desc': '我不编写代码，但我使用软件和技术',
                'next_step': '下一步 →',

                'profile': '个人资料',
                'preferences': '偏好设置',
                'account': '账户设置',
                'api_settings': 'API 设置',
                'profile_header': '个人资料',
                'profile_desc': '管理您的个人信息和账户设置',
                'preferences_header': '偏好设置',
                'preferences_desc': '自定义您的使用体验和界面外观',
                'username': '用户名',
                'company_name': '公司/组织名称',
                'user_type': '用户类型',
                'use_case': '使用场景',
                'theme': '界面主题',
                'language': '界面语言',
                'notifications': '通知设置',
                'light_theme': '浅色',
                'dark_theme': '深色',
                'system_theme': '跟随系统',
                'language_switched': '语言已切换为简体中文',
                'preview': '预览：',
                'save_changes': '保存更改',
                'reset': '重置',

                'new_message_notifications': '新消息通知',
                'system_update_notifications': '系统更新通知',
                'tips_notifications': '使用技巧通知',

                'account_header': '账户设置',
                'account_desc': '管理您的账户信息和安全选项',
                'account_security_header': '账户安全',
                'account_created_on': '账户创建于: ',
                'last_login_time': '上次登录时间: ',
                'change_password': '修改密码',
                
                'technical': '技术型用户',
                'non_technical': '非技术型用户',
                
                'customer_support': '客户支持',
                'companion': '伴侣',
                'healthcare': '医疗健康',
                'ecommerce': '电子商务',
                'other': '其他'
            }
        },
        'en-US': {
            name: 'English',
            flag: '🇺🇸',
            translations: {
                'welcome': 'Welcome to Metamind',
                'settings': 'Settings',
                'logout': 'Logout',
                'save': 'Save Changes',
                'cancel': 'Cancel',
                'confirm': 'Confirm',
                'loading': 'Loading...',
                'success': 'Operation Successful',
                'error': 'Operation Failed',
                
                'create_scene_title': 'Create Scene - Metamind',
                'edit_scene_title': 'Edit Scene - Metamind',
                'create_your_scene': 'Create Your Scene',
                'define_your_scene_desc': 'Define your exclusive scene, set tags and descriptions',
                'edit_your_scene': 'Edit Your Scene',
                'update_scene_info_desc': 'Update scene information, change tags and descriptions',
                'scene_name': 'Scene Name',
                'scene_name_placeholder': 'e.g., Science Advisor, History Expert',
                'tags': 'Tags',
                'tags_placeholder': 'Comma separated, e.g., science, education, physics',
                'description': 'Description',
                'description_placeholder': 'How would your scene introduce itself?',
                'reply_example': 'Reply Example',
                'reply_example_placeholder': 'e.g., Hello, I am your science advisor, I can answer any questions you have about physics.',
                'create_scene_button': 'Create Scene',
                'save_changes': 'Save Changes',
                
                'create_scene': 'Create Scene',
                'search_scenes': 'Search scenes...',
                'no_scenes_yet': 'You haven\'t created any scenes yet',
                'click_create_to_start': 'Click "Create Scene" button to start',
                'select_scene_or_create': 'Select a scene to start chatting, or create a new scene',
                'create_scene_desc': 'Define your exclusive scene, set tags and descriptions',
                'smart_chat': 'Smart Chat',
                'smart_chat_desc': 'Have natural and smooth conversations with AI',
                'multi_scene_management': 'Multi-Scene Management',
                'multi_scene_management_desc': 'Create and manage multiple scenes with different topics',
                
                'login_to_metamind': 'Login to Metamind',
                'enter_username_to_continue': 'Please enter your username to continue',
                'enter_username': 'Please enter username',
                'login': 'Login',
                
                'help_personalize_experience': 'Help us personalize your experience. You can change these settings later.',
                'technical_desc': 'I write code or develop software',
                'non_technical_desc': 'I don\'t write code, but I use software and technology',
                'next_step': 'Next →',
                
                'profile': 'Profile',
                'preferences': 'Preferences',
                'account': 'Account Settings',
                'api_settings': 'API Settings',
                'profile_header': 'Profile',
                'profile_desc': 'Manage your personal information and account settings',
                'preferences_header': 'Preferences',
                'preferences_desc': 'Customize your user experience and interface appearance',
                'username': 'Username',
                'company_name': 'Company/Organization',
                'user_type': 'User Type',
                'use_case': 'Use Case',
                'theme': 'Interface Theme',
                'language': 'Interface Language',
                'notifications': 'Notification Settings',
                'light_theme': 'Light',
                'dark_theme': 'Dark',
                'system_theme': 'Follow System',
                'language_switched': 'Language switched to English',
                'preview': 'Preview:',
                'save_changes': 'Save Changes',
                'reset': 'Reset',
                
                'dashboard': 'Dashboard',
                'back_to_dashboard': 'Back to Dashboard',
                
                'technical': 'Technical User',
                'non_technical': 'Non-Technical User',
                
                'customer_support': 'Customer Support',
                'companion': 'Companion',
                'healthcare': 'Healthcare',
                'ecommerce': 'eCommerce',
                'other': 'Other'
            }
        }
    };
    
    let currentLanguage = 'zh-CN';
    function init() {
        const savedLanguage = localStorage.getItem('selectedLanguage');
        if (savedLanguage && languages[savedLanguage]) {
            currentLanguage = savedLanguage;
        } else {
            const browserLang = navigator.language || navigator.userLanguage;
            if (browserLang.startsWith('en')) {
                currentLanguage = 'en-US';
            } else {
                currentLanguage = 'zh-CN';
            }
        }
        applyLanguage(currentLanguage);
    }
    
    function setLanguage(langCode) {
        if (!languages[langCode]) {
            console.warn(`Language ${langCode} is not supported`);
            return false;
        }
        
        currentLanguage = langCode;
        localStorage.setItem('selectedLanguage', langCode);
        applyLanguage(langCode);
        document.dispatchEvent(new CustomEvent('languageChanged', {
            detail: { language: langCode }
        }));        
        return true;
    }
    
    function applyLanguage(langCode) {
        const lang = languages[langCode];
        if (!lang) return;
        document.documentElement.lang = langCode;
        const translatableElements = document.querySelectorAll('[data-translate]');
        translatableElements.forEach(element => {
            const key = element.getAttribute('data-translate');
            const translation = lang.translations[key];
            if (translation) {
                if (element.tagName === 'INPUT' && element.type === 'submit') {
                    element.value = translation;
                } else if (element.tagName === 'INPUT' && element.placeholder !== undefined) {
                    element.placeholder = translation;
                } else {
                    element.textContent = translation;
                }
            }
        });
        const titleElement = document.querySelector('title');
        if (titleElement) {
            if (titleElement.textContent.includes('设置') || titleElement.textContent.includes('Settings')) {
                titleElement.textContent = lang.translations.settings + ' - Metamind';
            } else if (titleElement.textContent.includes('Dashboard')) {
                titleElement.textContent = lang.translations.dashboard + ' - Metamind';
            } else if (titleElement.textContent.includes('登录') || titleElement.textContent.includes('Login')) {
                titleElement.textContent = lang.translations.login + ' - Metamind';
            } else if (titleElement.textContent.includes('欢迎') || titleElement.textContent.includes('Welcome')) {
                titleElement.textContent = lang.translations.welcome;
            }
        }
    }

    function translate(key, langCode = null) {
        const lang = languages[langCode || currentLanguage];
        return lang ? (lang.translations[key] || key) : key;
    }
    
    function getCurrentLanguage() {
        return currentLanguage;
    }
    
    function getSupportedLanguages() {
        return Object.keys(languages).map(code => ({
            code: code,
            name: languages[code].name,
            flag: languages[code].flag
        }));
    }
    
    function isLanguageSupported(langCode) {
        return !!languages[langCode];
    }
    
    return {
        init: init,
        setLanguage: setLanguage,
        getCurrentLanguage: getCurrentLanguage,
        getSupportedLanguages: getSupportedLanguages,
        isLanguageSupported: isLanguageSupported,
        translate: translate,
        languages: languages
    };
})();

document.addEventListener('DOMContentLoaded', function() {
    window.MetamindLanguage.init();
});

document.addEventListener('languageChanged', function(event) {
    console.log('Language changed to:', event.detail.language);
});

