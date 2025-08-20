document.addEventListener('DOMContentLoaded', function() {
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
    const searchInput = document.getElementById('scene-search-input');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const sceneItems = document.querySelectorAll('.scene-item');
            
            sceneItems.forEach(item => {
                const sceneName = item.querySelector('.scene-name').textContent.toLowerCase();
                const sceneDesc = item.querySelector('.scene-description')?.textContent.toLowerCase() || '';
                
                if (sceneName.includes(searchTerm) || sceneDesc.includes(searchTerm)) {
                    item.style.display = '';
                } else {
                    item.style.display = 'none';
                }
            });
        });
    }
    const featureCards = document.querySelectorAll('.feature-card');
    if (featureCards.length > 0) {
        featureCards.forEach(card => {
            card.addEventListener('mouseenter', function() {
                this.style.transform = 'translateY(-10px)';
                this.style.boxShadow = '0 10px 20px rgba(0, 0, 0, 0.1)';
            });
            
            card.addEventListener('mouseleave', function() {
                this.style.transform = '';
                this.style.boxShadow = '';
            });
        });
    }
    const sceneItems = document.getElementById('scene-items');
    if (sceneItems) {
        const emptyState = sceneItems.querySelector('.empty-state');
        const sceneLinks = sceneItems.querySelectorAll('.scene-item');
        if (sceneLinks.length > 0 && emptyState) {
            emptyState.style.display = 'none';
        }
    }
    
    if (window.MetamindTheme) {
        window.MetamindTheme.applyTheme();
    }
});

