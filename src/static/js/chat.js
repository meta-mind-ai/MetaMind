document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM Content Loaded');
    const chatInput = document.getElementById('chat-input');
    const sendButton = document.getElementById('send-message-btn');
    const chatMessages = document.getElementById('chat-messages');
    const clearChatBtn = document.getElementById('clear-chat-btn');
    const deleteSceneBtn = document.getElementById('delete-scene-btn');
    const deleteForm = document.getElementById('delete-form');
    if (!chatInput || !sendButton || !chatMessages) {
        console.error('Required DOM elements not found:', {
            chatInput: !!chatInput,
            sendButton: !!sendButton,
            chatMessages: !!chatMessages
        });
        return;
    }
    console.log('Scene ID:', sceneId);
    chatInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = (this.scrollHeight) + 'px';
    });

    function sendMessage() {
        console.log('Sending message...');
        const message = chatInput.value.trim();
        if (!message) return;
        addMessageToChat('user', message);
        showTypingIndicator();
        chatInput.value = '';
        chatInput.style.height = 'auto';
        fetch(`/api/scenes/${sceneId}/messages`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ content: message }),
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('网络响应不正常');
            }
            return response.json();
        })
        .then(data => {
            console.log('Message sent successfully:', data);
            removeTypingIndicator();
            addMessageToChat('ai', data.ai_message.content);
        })
        .catch(error => {
            console.error('发送消息时出错:', error);
            removeTypingIndicator();
            const errorDiv = document.createElement('div');
            errorDiv.className = 'system-message error';
            errorDiv.textContent = '发送消息失败，请重试。';
            chatMessages.appendChild(errorDiv);
        });
    }
    
    function addMessageToChat(sender, content) {
        const welcomeMessage = chatMessages.querySelector('.welcome-message');
        if (welcomeMessage) {
            welcomeMessage.remove();
        }
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender === 'user' ? 'user-message' : 'ai-message'}`;
        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        avatarDiv.textContent = sender === 'user' ? 
            document.querySelector('.avatar-btn .avatar').textContent : 
            document.querySelector('.chat-scene-info .scene-avatar').textContent;
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        const textDiv = document.createElement('div');
        textDiv.className = 'message-text markdown-content';
        if (sender === 'ai') {
            textDiv.innerHTML = marked.parse(content);
        } else {
            textDiv.textContent = content;
        }       
        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        const now = new Date();
        timeDiv.textContent = now.toLocaleString();
        contentDiv.appendChild(textDiv);
        contentDiv.appendChild(timeDiv);
        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(contentDiv);
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function showTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.className = 'typing-indicator';
        typingDiv.id = 'typing-indicator';
        for (let i = 0; i < 3; i++) {
            const dot = document.createElement('div');
            dot.className = 'typing-dot';
            typingDiv.appendChild(dot);
        }
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    function removeTypingIndicator() {
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }
    if (sendButton) {
        sendButton.addEventListener('click', sendMessage);
    }
    if (chatInput) {
        chatInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
    }
    if (clearChatBtn) {
        clearChatBtn.addEventListener('click', function() {
            if (confirm('确定要清空所有聊天记录吗？此操作不可撤销。')) {
                fetch(`/api/scenes/${sceneId}/messages/clear`, {
                    method: 'POST',
                })
                .then(response => {
                    if (!response.ok) {
                        throw new Error('网络响应不正常');
                    }
                    return response.json();
                })
                .then(data => {
                    chatMessages.innerHTML = '';
                    const welcomeDiv = document.createElement('div');
                    welcomeDiv.className = 'welcome-message';
                    welcomeDiv.innerHTML = `
                        <h2>欢迎与 ${document.querySelector('.scene-title').textContent} 聊天</h2>
                        <p>开始发送消息吧！</p>
                    `;
                    chatMessages.appendChild(welcomeDiv);
                })
                .catch(error => {
                    console.error('清空聊天记录时出错:', error);
                    alert('清空聊天记录失败，请重试。');
                });
            }
        });
    }
    
    if (deleteSceneBtn && deleteForm) {
        deleteSceneBtn.addEventListener('click', function() {
            if (confirm('确定要删除此场景吗？所有聊天记录将被永久删除。此操作不可撤销。')) {
                deleteForm.submit();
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
                const sceneDesc = item.querySelector('.scene-description').textContent.toLowerCase();
                
                if (sceneName.includes(searchTerm) || sceneDesc.includes(searchTerm)) {
                    item.style.display = '';
                } else {
                    item.style.display = 'none';
                }
            });
        });
    }
    
    let debugMode = false;
    const memoryBtn = document.getElementById('metamind-memory-btn');
    if (memoryBtn) {
        memoryBtn.addEventListener('click', function() {
            showMetamindMemory();
        });
    }
    
    const debugBtn = document.getElementById('metamind-debug-btn');
    if (debugBtn) {
        debugBtn.addEventListener('click', function() {
            debugMode = !debugMode;
            debugBtn.classList.toggle('active', debugMode);
            debugBtn.innerHTML = debugMode ? 
                '<i class="fas fa-bug"></i> 调试(开)' : 
                '<i class="fas fa-bug"></i> 调试';
            
            if (debugMode) {
                showSystemMessage('调试模式已开启，下次发送消息时将显示详细信息。');
            } else {
                showSystemMessage('调试模式已关闭。');
            }
        });
    }
    
    function showMetamindMemory() {
        fetch(`/api/metamind/memory/${sceneId}`)
        .then(response => response.json())
        .then(data => {
            const memory = data.memory;
            let memoryContent = '';
            
            if (memory && memory.summary) {
                memoryContent = `
                    <h3>AI记忆摘要</h3>
                    <div class="memory-content">
                        ${memory.summary.split('\n').map(line => `<p>${line}</p>`).join('')}
                    </div>
                `;
            } else {
                memoryContent = '<p>暂无AI记忆信息。</p>';
            }
            
            showModal('AI记忆', memoryContent);
        })
        .catch(error => {
            console.error('获取AI记忆失败:', error);
            showModal('错误', '<p>获取AI记忆信息失败，请重试。</p>');
        });
    }
    
    function showSystemMessage(message) {
        const systemDiv = document.createElement('div');
        systemDiv.className = 'system-message';
        systemDiv.textContent = message;
        chatMessages.appendChild(systemDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        setTimeout(() => {
            if (systemDiv.parentNode) {
                systemDiv.remove();
            }
        }, 3000);
    }
    
    function showModal(title, content) {
        const modal = document.createElement('div');
        modal.className = 'modal-overlay';
        modal.innerHTML = `
            <div class="modal-content">
                <div class="modal-header">
                    <h3>${title}</h3>
                    <button class="modal-close">&times;</button>
                </div>
                <div class="modal-body">
                    ${content}
                </div>
            </div>
        `;
        document.body.appendChild(modal);
        modal.querySelector('.modal-close').addEventListener('click', () => {
            modal.remove();
        });
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                modal.remove();
            }
        });
    }

    const originalSendMessage = sendMessage;
    sendMessage = function() {
        const message = chatInput.value.trim();
        if (!message) return;
        addMessageToChat('user', message);
        showTypingIndicator();
        chatInput.value = '';
        chatInput.style.height = 'auto';
        const requestBody = { 
            content: message,
            debug: debugMode 
        };
        fetch(`/api/scenes/${sceneId}/messages`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(requestBody),
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('网络响应不正常');
            }
            return response.json();
        })
        .then(data => {
            removeTypingIndicator();
            addMessageToChat('ai', data.ai_message.content);
            if (debugMode && data.metamind_debug) {
                showDebugInfo(data.metamind_debug);
            }
        })
        .catch(error => {
            console.error('发送消息时出错:', error);
            removeTypingIndicator();
            const errorDiv = document.createElement('div');
            errorDiv.className = 'system-message error';
            errorDiv.textContent = '发送消息失败，请重试。';
            chatMessages.appendChild(errorDiv);
        });
    };
    

    function showDebugInfo(debugData) {
        const debugDiv = document.createElement('div');
        debugDiv.className = 'debug-info';
        
        let debugContent = '<h4>MetaMind调试信息</h4>';
        debugContent += '<pre style="white-space: pre-wrap; word-wrap: break-word; max-width: 100%; overflow-x: auto;">' + 
            JSON.stringify(debugData, null, 2) + '</pre>';
        
        debugDiv.innerHTML = debugContent;
        chatMessages.appendChild(debugDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    if (chatMessages) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});
