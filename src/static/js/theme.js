const THEME_LIGHT = 'light';
const THEME_DARK = 'dark';
const THEME_SYSTEM = 'system';

document.addEventListener('DOMContentLoaded', function() {
    applyTheme();
    if (window.matchMedia) {
        const darkModeMediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
        darkModeMediaQuery.addEventListener('change', function() {
            applyTheme(); 
        });
    }
    const themeOptions = document.querySelectorAll('input[name="theme"]');
    if (themeOptions.length > 0) {
        themeOptions.forEach(option => {
            option.addEventListener('change', function() {
                const theme = this.value;
                setTheme(theme);
            });
        });
    }
});


function setTheme(theme) {
    localStorage.setItem('theme', theme);
    applyTheme();
    updateThemeSelector(theme);
    console.log(`主题已切换为: ${theme}`);
}


function applyTheme() {
    const savedTheme = localStorage.getItem('theme') || THEME_LIGHT;
    let effectiveTheme = savedTheme;
    if (savedTheme === THEME_SYSTEM && window.matchMedia) {
        const prefersDarkMode = window.matchMedia('(prefers-color-scheme: dark)').matches;
        effectiveTheme = prefersDarkMode ? THEME_DARK : THEME_LIGHT;
    }
    document.body.classList.remove('theme-light', 'theme-dark');
    document.body.classList.add(`theme-${effectiveTheme}`);
    updateMetaThemeColor(effectiveTheme);
}


function updateThemeSelector(theme) {
    const themeInput = document.querySelector(`input[name="theme"][value="${theme}"]`);
    if (themeInput) {
        themeInput.checked = true;
    }
}


function updateMetaThemeColor(theme) {
    let metaThemeColor = document.querySelector('meta[name="theme-color"]');
    
    if (!metaThemeColor) {
        metaThemeColor = document.createElement('meta');
        metaThemeColor.name = 'theme-color';
        document.head.appendChild(metaThemeColor);
    }
    metaThemeColor.content = theme === THEME_DARK ? '#111827' : '#ffffff';
}

window.MetamindTheme = {
    setTheme,
    applyTheme,
    THEME_LIGHT,
    THEME_DARK,
    THEME_SYSTEM
};

