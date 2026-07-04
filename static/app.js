// app.js

let socket = null;
let currentApiKey = 'demo-composer-key';
let isConnecting = false;

// User definition
const USER_PROFILES = {
    'demo-composer-key': { name: 'Lucas Compositor', role: 'composer', avatar: '🎹' },
    'demo-listener-key': { name: 'Maria Ouvinte', role: 'listener', avatar: '🎧' },
    'demo-admin-key': { name: 'Admin Studio', role: 'admin', avatar: '🛡️' }
};

// Initialize App
document.addEventListener('DOMContentLoaded', () => {
    // Set default select option
    document.getElementById('user-selector').value = currentApiKey;
    updateUserProfile();
    connectWebSocket();
});

// Update Profile info in UI
function updateUserProfile() {
    const profile = USER_PROFILES[currentApiKey];
    document.getElementById('current-user-name').innerText = profile.name;
    document.getElementById('current-user-role').innerText = profile.role;
    document.querySelector('.user-profile .avatar').innerText = profile.avatar;

    // Show/hide admin section
    const adminHeader = document.getElementById('admin-header');
    const adminBtn = document.getElementById('admin-logs-btn');
    if (profile.role === 'admin') {
        adminHeader.style.display = 'block';
        adminBtn.style.display = 'flex';
    } else {
        adminHeader.style.display = 'none';
        adminBtn.style.display = 'none';
    }
}

// Connect to WebSocket Server
function connectWebSocket() {
    if (socket && socket.readyState === WebSocket.OPEN) return;
    if (isConnecting) return;

    isConnecting = true;
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/chat`;

    socket = new WebSocket(wsUrl);

    socket.onopen = () => {
        isConnecting = false;
        // Send initial auth key
        socket.send(JSON.stringify({ api_key: currentApiKey }));
    };

    socket.onmessage = (event) => {
        const data = JSON.parse(event.data);

        if (data.type === 'system') {
            appendMessage('system', data.text);
        } else if (data.type === 'content') {
            appendStreamContent(data.text);
        } else if (data.type === 'typing') {
            toggleTyping(data.active);
        } else if (data.type === 'error') {
            appendMessage('bot', `❌ Erro: ${data.text}`);
        }
    };

    socket.onclose = () => {
        isConnecting = false;
        appendMessage('system', 'Conexão perdida. Reconectando em 3 segundos...');
        setTimeout(connectWebSocket, 3000);
    };

    socket.onerror = (error) => {
        console.error('WebSocket Error:', error);
        isConnecting = false;
    };
}

// Switch User Profile
function switchUser() {
    const selector = document.getElementById('user-selector');
    currentApiKey = selector.value;
    updateUserProfile();

    // Reset connection
    if (socket) {
        socket.close();
    }
    // Clean chat messages
    const container = document.getElementById('messages-container');
    container.innerHTML = `<div class="message system-msg"><div class="message-content">Sessão alterada para ${USER_PROFILES[currentApiKey].name}</div></div>`;
    
    // Connect with new user context
    connectWebSocket();
}

// Append a standard message bubble
function appendMessage(sender, text) {
    const container = document.getElementById('messages-container');
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${sender === 'user' ? 'user-msg' : sender === 'bot' ? 'bot-msg' : 'system-msg'}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.innerHTML = parseMarkdown(text);

    msgDiv.appendChild(contentDiv);
    container.appendChild(msgDiv);
    container.scrollTop = container.scrollHeight;
}

// Handle streaming responses (aggregate chunks in real time)
let currentBotMessageDiv = null;

function appendStreamContent(text) {
    const container = document.getElementById('messages-container');
    
    if (!currentBotMessageDiv) {
        currentBotMessageDiv = document.createElement('div');
        currentBotMessageDiv.className = 'message bot-msg';
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        currentBotMessageDiv.appendChild(contentDiv);
        container.appendChild(currentBotMessageDiv);
    }

    const contentDiv = currentBotMessageDiv.querySelector('.message-content');
    contentDiv.setAttribute('raw-text', (contentDiv.getAttribute('raw-text') || '') + text);
    contentDiv.innerHTML = parseMarkdown(contentDiv.getAttribute('raw-text'));
    
    container.scrollTop = container.scrollHeight;
}

// Toggle typing indicator
function toggleTyping(active) {
    const indicator = document.getElementById('typing-indicator');
    if (active) {
        indicator.style.display = 'flex';
        currentBotMessageDiv = null; // Reset stream aggregation container
    } else {
        indicator.style.display = 'none';
        currentBotMessageDiv = null;
    }
}

// Submit chat message
function sendMessage(event) {
    if (event) event.preventDefault();

    const input = document.getElementById('chat-input');
    const text = input.value.trim();

    if (!text) return;

    // Render User Message
    appendMessage('user', text);
    input.value = '';

    // Send via WebSocket
    if (socket && socket.readyState === WebSocket.OPEN) {
        socket.send(JSON.stringify({ message: text }));
    } else {
        appendMessage('system', 'Falha no envio: WebSocket desconectado.');
    }
}

// Trigger Quick Actions
function sendQuickAction(action) {
    const input = document.getElementById('chat-input');
    if (action === 'compor') {
        input.value = 'Quero compor uma música no estilo bossa nova sobre o fim de tarde na praia em tom de G';
    } else if (action === 'acordes') {
        input.value = 'Sugira acordes e linha de baixo para guitarra e teclado no tom de C maior estilo pop';
    } else if (action === 'playlist') {
        input.value = 'Gere uma playlist para momentos relaxar com 5 clássicos';
    } else if (action === 'descoberta') {
        input.value = 'Mostre os detalhes da música Garota de Ipanema';
    }
    input.focus();
}

// Toggle modals
function toggleModal(modalId, show) {
    const modal = document.getElementById(modalId);
    modal.style.display = show ? 'flex' : 'none';
}

// Load Audit Logs (Admin only)
async function loadAuditLogs() {
    try {
        const response = await fetch('/api/audit', {
            headers: {
                'api-key': currentApiKey
            }
        });
        if (!response.ok) throw new Error('Acesso negado.');

        const logs = await response.json();
        const tbody = document.getElementById('audit-log-rows');
        tbody.innerHTML = '';

        logs.forEach(log => {
            const tr = document.createElement('tr');
            const date = new Date(log.timestamp).toLocaleString('pt-BR');
            tr.innerHTML = `
                <td><code>${date}</code></td>
                <td><strong>${log.user_id}</strong></td>
                <td><span class="badge">${log.action}</span></td>
                <td><pre style="font-size: 11px; margin: 0; background: transparent; padding: 0;">${JSON.stringify(log.details)}</pre></td>
            `;
            tbody.appendChild(tr);
        });

        toggleModal('audit-modal', true);
    } catch (err) {
        alert('Erro ao carregar auditoria: ' + err.message);
    }
}

// Simple client-side markdown parser
function parseMarkdown(text) {
    if (!text) return '';
    let html = text
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');

    // Headings
    html = html.replace(/^### (.*$)/gim, '<h3>$1</h3>');
    html = html.replace(/^## (.*$)/gim, '<h2>$1</h2>');
    html = html.replace(/^# (.*$)/gim, '<h1>$1</h1>');

    // Bold / Italic
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');
    html = html.replace(/`(.*?)`/g, '<code>$1</code>');

    // Pre blocks
    html = html.replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>');

    // Markdown Tables parser
    const lines = html.split('\n');
    let inTable = false;
    let tableHtml = '';

    for (let i = 0; i < lines.length; i++) {
        let line = lines[i].trim();
        if (line.startsWith('|') && line.endsWith('|')) {
            if (!inTable) {
                inTable = true;
                tableHtml = '<table>';
            }
            
            // Skip divider rows like |---|---|
            if (line.includes('---') || line.includes(':---')) {
                continue;
            }

            const cells = line.split('|').map(c => c.trim()).filter((_, idx, arr) => idx > 0 && idx < arr.length - 1);
            const tag = tableHtml.includes('<th>') ? 'td' : 'th';
            
            tableHtml += '<tr>' + cells.map(c => `<${tag}>${c}</${tag}>`).join('') + '</tr>';
        } else {
            if (inTable) {
                inTable = false;
                tableHtml += '</table>';
                lines[i - 1] = tableHtml;
                tableHtml = '';
            }
        }
    }
    if (inTable) {
        tableHtml += '</table>';
        lines[lines.length - 1] = tableHtml;
    }
    html = lines.join('\n');

    // Newlines
    html = html.replace(/\n/g, '<br>');

    return html;
}
