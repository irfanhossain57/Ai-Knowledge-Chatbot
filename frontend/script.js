let token = null;
let sessionId = localStorage.getItem('sessionId') || ('session_' + Math.random().toString(36).substring(2));
localStorage.setItem('sessionId', sessionId);

const API_BASE = 'http://localhost:8000';

// DOM elements
const chatMessages = document.getElementById('chatMessages');
const questionInput = document.getElementById('questionInput');
const sendBtn = document.getElementById('sendBtn');
const loginBtn = document.getElementById('loginBtn');
const registerBtn = document.getElementById('registerBtn');
const logoutBtn = document.getElementById('logoutBtn');
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadFileBtn = document.getElementById('uploadFileBtn');
const addWebBtn = document.getElementById('addWebBtn');
const uploadStatusMsg = document.getElementById('uploadStatusMsg');
const docManageArea = document.getElementById('docManageArea');
const toggleDocsBtn = document.getElementById('toggleDocsBtn');
const docListContainer = document.getElementById('docListContainer');
const docListDiv = document.getElementById('docList');

// Helper: show status in sidebar
function showStatus(msg, isError = false) {
    uploadStatusMsg.textContent = msg;
    uploadStatusMsg.style.color = isError ? '#e03131' : '#2c3e50';
    setTimeout(() => uploadStatusMsg.textContent = '', 4000);
}

// Append message to chat
function appendMessage(role, content, sources = null) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${role}-message`;
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    bubble.innerText = content;
    msgDiv.appendChild(bubble);
    if (sources && sources.length) {
        const srcSpan = document.createElement('div');
        srcSpan.className = 'sources';
        srcSpan.innerText = `📄 Sources: ${sources.join(', ')}`;
        msgDiv.appendChild(srcSpan);
    }
    chatMessages.appendChild(msgDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addSystemMessage(msg) {
    const sysDiv = document.createElement('div');
    sysDiv.className = 'system-msg';
    sysDiv.innerText = msg;
    chatMessages.appendChild(sysDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// Ask question
async function askQuestion(question) {
    if (!token) { addSystemMessage('Please login first.'); return; }
    appendMessage('user', question);
    questionInput.value = '';
    sendBtn.disabled = true;
    try {
        const res = await fetch(`${API_BASE}/chat/`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
            body: JSON.stringify({ question, session_id: sessionId })
        });
        if (!res.ok) {
            if (res.status === 401) { addSystemMessage('Session expired. Login again.'); logout(); return; }
            throw new Error(`HTTP ${res.status}`);
        }
        const data = await res.json();
        appendMessage('bot', data.answer, data.sources);
    } catch (err) {
        appendMessage('bot', 'Error connecting to server.');
        console.error(err);
    } finally { sendBtn.disabled = false; questionInput.focus(); }
}

// Upload file (PDF/TXT)
async function uploadFile(file) {
    const ext = file.name.split('.').pop().toLowerCase();
    if (!['pdf','txt'].includes(ext)) { showStatus('❌ Only PDF/TXT', true); return; }
    const title = file.name.replace(/\.[^/.]+$/, '');
    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', title);
    const endpoint = ext === 'pdf' ? '/admin/upload-pdf' : '/admin/upload-text';
    try {
        const res = await fetch(`${API_BASE}${endpoint}`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` },
            body: formData
        });
        if (!res.ok) throw new Error(await res.text());
        const result = await res.json();
        showStatus(`✅ "${title}" added (${result.chunks_indexed} chunks).`);
        addSystemMessage(`📄 "${title}" added.`);
        await loadDocuments(); // refresh document list
    } catch (err) { showStatus(`❌ ${err.message}`, true); }
    fileInput.value = '';
}

// Add webpage
async function addWebpage() {
    const url = prompt('Enter webpage URL (e.g., https://example.com):');
    if (!url) return;
    const title = prompt('Title for this webpage:');
    if (!title) return;
    try {
        const res = await fetch(`${API_BASE}/admin/webpage?url=${encodeURIComponent(url)}&title=${encodeURIComponent(title)}`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!res.ok) throw new Error(await res.text());
        const result = await res.json();
        showStatus(`✅ Webpage "${title}" added (${result.chunks_indexed} chunks).`);
        addSystemMessage(`🌐 "${title}" added.`);
        await loadDocuments(); // refresh
    } catch (err) { showStatus(`❌ ${err.message}`, true); }
}

// Load list of documents from backend
async function loadDocuments() {
    if (!token) return;
    try {
        const res = await fetch(`${API_BASE}/admin/documents`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!res.ok) throw new Error('Failed to fetch documents');
        const docs = await res.json();
        if (!docs.length) {
            docListDiv.innerHTML = '<em>No documents yet.</em>';
            return;
        }
        docListDiv.innerHTML = '';
        docs.forEach(doc => {
            const item = document.createElement('div');
            item.style.cssText = 'display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; background: white; padding: 6px; border-radius: 6px;';
            const info = document.createElement('span');
            info.style.fontSize = '0.8rem';
            info.style.flex = 1;
            info.textContent = `${doc.title} (${doc.type})`;
            const delBtn = document.createElement('button');
            delBtn.textContent = 'Delete';
            delBtn.style.cssText = 'background:#dc3545; color:white; border:none; border-radius:4px; padding:4px 8px; cursor:pointer; font-size:0.7rem;';
            delBtn.onclick = async () => {
                if (confirm(`Delete "${doc.title}"? This will remove it from the knowledge base.`)) {
                    await deleteDocument(doc.id);
                }
            };
            item.appendChild(info);
            item.appendChild(delBtn);
            docListDiv.appendChild(item);
        });
    } catch (err) {
        console.error(err);
        docListDiv.innerHTML = '<em>Error loading documents.</em>';
    }
}

// Delete a document by ID
async function deleteDocument(docId) {
    try {
        const res = await fetch(`${API_BASE}/admin/document/${docId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!res.ok) throw new Error(await res.text());
        showStatus(`✅ Document deleted.`);
        addSystemMessage(`Document removed from knowledge base.`);
        await loadDocuments(); // refresh list
    } catch (err) {
        showStatus(`❌ Delete failed: ${err.message}`, true);
    }
}

// Authentication
async function login(username, password) {
    const form = new URLSearchParams();
    form.append('username', username);
    form.append('password', password);
    const res = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: form
    });
    if (!res.ok) throw new Error('Login failed');
    const data = await res.json();
    token = data.access_token;
    localStorage.setItem('chatbot_token', token);
    addSystemMessage(`Logged in as ${username}.`);
    questionInput.disabled = false;
    sendBtn.disabled = false;
    loginBtn.style.display = 'none';
    registerBtn.style.display = 'none';
    logoutBtn.style.display = 'inline-block';
    uploadArea.style.display = 'block';
    docManageArea.style.display = 'block';
    await loadDocuments(); // load document list after login
    questionInput.focus();
}

function logout() {
    token = null;
    localStorage.removeItem('chatbot_token');
    questionInput.disabled = true;
    sendBtn.disabled = true;
    loginBtn.style.display = 'inline-block';
    registerBtn.style.display = 'inline-block';
    logoutBtn.style.display = 'none';
    uploadArea.style.display = 'none';
    docManageArea.style.display = 'none';
    docListContainer.style.display = 'none';
    addSystemMessage('Logged out.');
}

async function register(username, password) {
    const res = await fetch(`${API_BASE}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
    });
    if (!res.ok) throw new Error((await res.json()).detail || 'Registration failed');
    addSystemMessage('Registration successful! Please login.');
}

// Toggle document list visibility
toggleDocsBtn.onclick = () => {
    if (docListContainer.style.display === 'none') {
        docListContainer.style.display = 'block';
        loadDocuments(); // refresh when opened
    } else {
        docListContainer.style.display = 'none';
    }
};

// Event listeners
sendBtn.onclick = () => { const q = questionInput.value.trim(); if (q) askQuestion(q); };
questionInput.onkeypress = (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendBtn.click(); } };
loginBtn.onclick = () => { const u = prompt('Username:'); if(u) { const p = prompt('Password:'); login(u,p).catch(e => addSystemMessage(e.message)); } };
registerBtn.onclick = async () => { const u = prompt('Choose username:'); if(u) { const p = prompt('Password:'); await register(u,p).catch(e => addSystemMessage(e.message)); } };
logoutBtn.onclick = logout;
uploadFileBtn.onclick = () => fileInput.click();
fileInput.onchange = (e) => { if(e.target.files.length) uploadFile(e.target.files[0]); };
addWebBtn.onclick = addWebpage;

// Auto‑login
const stored = localStorage.getItem('chatbot_token');
if (stored) {
    token = stored;
    questionInput.disabled = false;
    sendBtn.disabled = false;
    loginBtn.style.display = 'none';
    registerBtn.style.display = 'none';
    logoutBtn.style.display = 'inline-block';
    uploadArea.style.display = 'block';
    docManageArea.style.display = 'block';
    addSystemMessage('Welcome back! You are logged in.');
    loadDocuments(); // load document list
    questionInput.focus();
}