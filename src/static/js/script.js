document.addEventListener('DOMContentLoaded', function() {
    const typeCards = document.querySelectorAll('.card');
    if (typeCards.length > 0) {
        typeCards.forEach(card => {
            card.addEventListener('click', function() {
                const radio = this.querySelector('input[type="radio"]');
                if (radio) {
                    typeCards.forEach(c => {
                        const r = c.querySelector('input[type="radio"]');
                        if (r) {
                            r.checked = false;
                        }
                    });
                    radio.checked = true;
                }
            });
        });
        
        const checkedRadio = document.querySelector('.card input[type="radio"]:checked');
        if (checkedRadio) {
            const card = checkedRadio.closest('.card');
            if (card) {
                card.click();
            }
        }
    }
    
    const profileBtn = document.getElementById('profile-btn');
    const profileDropdown = document.getElementById('profile-dropdown');
    
    if (profileBtn && profileDropdown) {
        profileBtn.addEventListener('click', function(e) {
            e.stopPropagation();
            profileDropdown.classList.toggle('show');
        });
        
        document.addEventListener('click', function(e) {
            if (profileDropdown.classList.contains('show') && !profileBtn.contains(e.target)) {
                profileDropdown.classList.remove('show');
            }
        });
    }

    const useOptions = document.querySelectorAll('.option');
    if (useOptions.length > 0) {
        useOptions.forEach(option => {
            option.addEventListener('click', function() {
                const radio = this.querySelector('input[type="radio"]');
                if (radio) {
                    useOptions.forEach(opt => {
                        opt.classList.remove('selected');
                    });
                    
                    radio.checked = true;
                    this.classList.add('selected');
                }
            });
            
            const radio = option.querySelector('input[type="radio"]');
            if (radio && radio.checked) {
                option.classList.add('selected');
            }
        });
    }

    const customInput = document.querySelector('.custom-input');
    if (customInput) {
        customInput.addEventListener('focus', function() {
            const radio = document.getElementById('custom');
            if (radio) {
                const options = document.querySelectorAll('.option');
                options.forEach(opt => {
                    opt.classList.remove('selected');
                });
                
                radio.checked = true;
                radio.closest('.option').classList.add('selected');
            }
        });
    }

    const copyButtons = document.querySelectorAll('.copy-btn');
    if (copyButtons.length > 0) {
        copyButtons.forEach(button => {
            button.addEventListener('click', function() {
                const codeBlock = this.closest('.code-block').querySelector('code');
                if (codeBlock) {
                    navigator.clipboard.writeText(codeBlock.textContent)
                        .then(() => {
                            const originalText = this.textContent;
                            this.textContent = '✓';
                            setTimeout(() => {
                                this.textContent = originalText;
                            }, 2000);
                        })
                        .catch(err => {
                            console.error('复制失败:', err);
                        });
                }
            });
        });
    }
});
