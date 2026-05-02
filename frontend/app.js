// Shader AI App - Main JavaScript
class ShaderAIApp {
    constructor() {
        this.API_URL = 'http://localhost:8000';
        this.socket = null;
        this.editor = null;
        this.gl = null;
        this.program = null;
        this.animationId = null;
        this.startTime = Date.now();
        this.currentShader = null;
        this.shaders = [];
        this.users = new Map();
        
        this.init();
    }

    init() {
        this.initEditor();
        this.initWebGL();
        this.initSocket();
        this.loadShaders();
        this.setupEventListeners();
        this.animate();
    }

    // ==================== EDITOR ====================
    initEditor() {
        this.editor = ace.edit('editor');
        this.editor.setTheme('ace/theme/monokai');
        this.editor.session.setMode('ace/mode/glsl');
        this.editor.setOptions({
            fontSize: 13,
            showPrintMargin: false,
            highlightActiveLine: true,
            enableLiveAutocompletion: true
        });
        
        // Default shader
        this.editor.setValue(`precision highp float;
uniform float u_time;
uniform vec2 u_resolution;
uniform vec2 u_mouse;

void main() {
    vec2 uv = gl_FragCoord.xy / u_resolution;
    vec3 col = 0.5 + 0.5 * cos(u_time + uv.xyx + vec3(0, 2, 4));
    gl_FragColor = vec4(col, 1.0);
}`, -1);
    }

    // ==================== WEBGL ====================
    initWebGL() {
        const canvas = document.getElementById('shaderCanvas');
        this.gl = canvas.getContext('webgl', { alpha: false, antialias: false });
        
        if (!this.gl) {
            this.showToast('WebGL not supported', 'error');
            return;
        }

        this.resizeCanvas();
        window.addEventListener('resize', () => this.resizeCanvas());
        
        // Mouse tracking
        this.mouse = { x: 0, y: 0 };
        canvas.addEventListener('mousemove', (e) => {
            const rect = canvas.getBoundingClientRect();
            this.mouse.x = e.clientX - rect.left;
            this.mouse.y = rect.height - (e.clientY - rect.top);
        });
    }

    resizeCanvas() {
        const canvas = document.getElementById('shaderCanvas');
        const container = canvas.parentElement;
        canvas.width = container.clientWidth;
        canvas.height = container.clientHeight;
        if (this.gl) {
            this.gl.viewport(0, 0, canvas.width, canvas.height);
        }
    }

    compileShader(source, type) {
        const shader = this.gl.createShader(type);
        this.gl.shaderSource(shader, source);
        this.gl.compileShader(shader);
        
        if (!this.gl.getShaderParameter(shader, this.gl.COMPILE_STATUS)) {
            const error = this.gl.getShaderInfoLog(shader);
            this.showToast('Shader compile error: ' + error, 'error');
            this.gl.deleteShader(shader);
            return null;
        }
        return shader;
    }

    runShader() {
        const vsSource = `
            attribute vec4 a_position;
            void main() {
                gl_Position = a_position;
            }
        `;
        
        const fsSource = this.editor.getValue();
        
        const vs = this.compileShader(vsSource, this.gl.VERTEX_SHADER);
        const fs = this.compileShader(fsSource, this.gl.FRAGMENT_SHADER);
        
        if (!vs || !fs) return;

        if (this.program) {
            this.gl.deleteProgram(this.program);
        }

        this.program = this.gl.createProgram();
        this.gl.attachShader(this.program, vs);
        this.gl.attachShader(this.program, fs);
        this.gl.linkProgram(this.program);

        if (!this.gl.getProgramParameter(this.program, this.gl.LINK_STATUS)) {
            this.showToast('Program link error', 'error');
            return;
        }

        // Setup fullscreen quad
        const positions = new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]);
        const buffer = this.gl.createBuffer();
        this.gl.bindBuffer(this.gl.ARRAY_BUFFER, buffer);
        this.gl.bufferData(this.gl.ARRAY_BUFFER, positions, this.gl.STATIC_DRAW);

        const positionLoc = this.gl.getAttribLocation(this.program, 'a_position');
        this.gl.enableVertexAttribArray(positionLoc);
        this.gl.vertexAttribPointer(positionLoc, 2, this.gl.FLOAT, false, 0, 0);

        this.showToast('Shader compiled successfully', 'success');
        
        // Broadcast to other users
        if (this.socket) {
            this.socket.emit('shader_preview', {
                code: fsSource,
                timestamp: Date.now()
            });
        }
    }

    animate() {
        if (!this.gl || !this.program) {
            this.animationId = requestAnimationFrame(() => this.animate());
            return;
        }

        const canvas = document.getElementById('shaderCanvas');
        
        this.gl.useProgram(this.program);
        
        // Update uniforms
        const time = (Date.now() - this.startTime) / 1000;
        const timeLoc = this.gl.getUniformLocation(this.program, 'u_time');
        const resLoc = this.gl.getUniformLocation(this.program, 'u_resolution');
        const mouseLoc = this.gl.getUniformLocation(this.program, 'u_mouse');
        
        if (timeLoc) this.gl.uniform1f(timeLoc, time);
        if (resLoc) this.gl.uniform2f(resLoc, canvas.width, canvas.height);
        if (mouseLoc) this.gl.uniform2f(mouseLoc, this.mouse.x, this.mouse.y);
        
        this.gl.drawArrays(this.gl.TRIANGLE_STRIP, 0, 4);
        
        // Update stats
        document.getElementById('time').textContent = time.toFixed(2);
        
        this.animationId = requestAnimationFrame(() => this.animate());
    }

    // ==================== SOCKET.IO ====================
    initSocket() {
        this.socket = io(this.API_URL);
        
        this.socket.on('connect', () => {
            document.getElementById('connectionStatus').className = 'live-dot';
            document.getElementById('connectionText').textContent = 'Connected';
            document.getElementById('connectionText').className = 'text-green-400';
        });
        
        this.socket.on('disconnect', () => {
            document.getElementById('connectionStatus').className = 'w-2 h-2 bg-red-500 rounded-full';
            document.getElementById('connectionText').textContent = 'Disconnected';
            document.getElementById('connectionText').className = 'text-red-400';
        });
        
        this.socket.on('shader_created', (shader) => {
            this.shaders.unshift(shader);
            this.renderShaderList();
            this.showToast(`New shader: ${shader.name}`, 'info');
        });
        
        this.socket.on('shader_updated', (shader) => {
            const idx = this.shaders.findIndex(s => s._id === shader._id);
            if (idx >= 0) this.shaders[idx] = shader;
            this.renderShaderList();
        });
        
        this.socket.on('shader_preview_update', (data) => {
            // Show preview from other user
            if (data.code && data.sid !== this.socket.id) {
                // Could show a split view or notification
                this.showToast('Another user updated the preview', 'info');
            }
        });
        
        this.socket.on('cursor_update', (data) => {
            this.updateUserCursor(data);
        });
        
        this.socket.on('chat_message', (data) => {
            this.addChatMessage(data);
        });
        
        this.socket.on('shaders_batch_generated', (data) => {
            this.showToast(`Generated ${data.count} shaders!`, 'success');
            this.loadShaders();
        });
    }

    // ==================== SHADERS API ====================
    async loadShaders() {
        try {
            const response = await fetch(`${this.API_URL}/api/shaders?limit=100`);
            this.shaders = await response.json();
            this.renderShaderList();
            document.getElementById('totalShaders').textContent = this.shaders.length;
        } catch (err) {
            this.showToast('Failed to load shaders', 'error');
        }
    }

    renderShaderList() {
        const container = document.getElementById('shaderList');
        container.innerHTML = this.shaders.map(shader => `
            <div class="shader-card glass rounded-lg p-3 cursor-pointer ${this.currentShader?._id === shader._id ? 'ring-1 ring-indigo-500' : ''}"
                 onclick="app.loadShader('${shader._id}')">
                <div class="flex justify-between items-start mb-1">
                    <h4 class="text-sm font-medium truncate">${shader.name}</h4>
                    <span class="text-xs text-gray-500">${shader.category}</span>
                </div>
                <p class="text-xs text-gray-500 truncate mb-2">${shader.description || 'No description'}</p>
                <div class="flex justify-between items-center">
                    <div class="flex gap-1">
                        ${(shader.tags || []).slice(0, 3).map(tag => 
                            `<span class="text-xs bg-gray-800 px-1.5 py-0.5 rounded">${tag}</span>`
                        ).join('')}
                    </div>
                    <div class="flex items-center gap-2 text-xs text-gray-500">
                        <span><i class="fas fa-eye mr-0.5"></i>${shader.views || 0}</span>
                        <span><i class="fas fa-heart mr-0.5"></i>${shader.likes || 0}</span>
                    </div>
                </div>
            </div>
        `).join('');
    }

    async loadShader(id) {
        try {
            const response = await fetch(`${this.API_URL}/api/shaders/${id}`);
            const shader = await response.json();
            
            this.currentShader = shader;
            this.editor.setValue(shader.code, -1);
            
            document.getElementById('currentShaderName').textContent = shader.name;
            document.getElementById('currentShaderCategory').textContent = shader.category;
            document.getElementById('shaderName').value = shader.name;
            document.getElementById('shaderCategory').value = shader.category;
            document.getElementById('shaderTags').value = (shader.tags || []).join(', ');
            document.getElementById('shaderDescription').value = shader.description || '';
            document.getElementById('statViews').textContent = shader.views || 0;
            document.getElementById('statLikes').textContent = shader.likes || 0;
            
            this.renderShaderList();
            this.runShader();
        } catch (err) {
            this.showToast('Failed to load shader', 'error');
        }
    }

    async saveShader() {
        const shaderData = {
            name: document.getElementById('shaderName').value || 'Untitled',
            code: this.editor.getValue(),
            category: document.getElementById('shaderCategory').value,
            tags: document.getElementById('shaderTags').value.split(',').map(t => t.trim()).filter(Boolean),
            description: document.getElementById('shaderDescription').value
        };

        try {
            let response;
            if (this.currentShader) {
                response = await fetch(`${this.API_URL}/api/shaders/${this.currentShader._id}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(shaderData)
                });
            } else {
                response = await fetch(`${this.API_URL}/api/shaders`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(shaderData)
                });
            }
            
            const result = await response.json();
            this.currentShader = result;
            this.showToast('Shader saved!', 'success');
            this.loadShaders();
        } catch (err) {
            this.showToast('Failed to save shader', 'error');
        }
    }

    async generateBatch() {
        try {
            this.showToast('Generating 450 shaders... This may take a while', 'info');
            
            // Generate in batches to avoid timeout
            for (let i = 0; i < 5; i++) {
                const response = await fetch(`${this.API_URL}/api/generate-shaders`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ count: 90, category: 'generated' })
                });
                const result = await response.json();
                this.showToast(`Batch ${i + 1}/5 complete: ${result.generated} shaders`, 'success');
            }
            
            this.loadShaders();
            this.showToast('All 450 shaders generated!', 'success');
        } catch (err) {
            this.showToast('Generation failed', 'error');
        }
    }

    // ==================== IMAGE UPLOAD ====================
    handleImageUpload(event) {
        const file = event.target.files[0];
        if (file) this.processImage(file);
    }

    handleDrop(event) {
        event.preventDefault();
        event.currentTarget.classList.remove('drag-active');
        const file = event.dataTransfer.files[0];
        if (file && file.type.startsWith('image/')) {
            this.processImage(file);
        }
    }

    processImage(file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            document.getElementById('uploadModal').classList.remove('hidden');
            document.getElementById('uploadPreview').classList.remove('hidden');
            document.getElementById('previewImage').src = e.target.result;
            this.currentUpload = file;
        };
        reader.readAsDataURL(file);
    }

    async analyzeImage() {
        if (!this.currentUpload) return;
        
        const btn = document.getElementById('analyzeBtn');
        btn.disabled = true;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin mr-1"></i> Analyzing...';
        
        try {
            const formData = new FormData();
            formData.append('file', this.currentUpload);
            
            const uploadRes = await fetch(`${this.API_URL}/api/upload`, {
                method: 'POST',
                body: formData
            });
            const uploadData = await uploadRes.json();
            
            const analyzeRes = await fetch(`${this.API_URL}/api/analyze-image/${uploadData.image_id}`);
            const analyzeData = await analyzeRes.json();
            
            // Show analysis
            document.getElementById('uploadAnalysis').classList.remove('hidden');
            document.getElementById('analysisResult').innerHTML = `
                <div class="space-y-1">
                    <div><span class="text-gray-500">Colors:</span> ${analyzeData.analysis.colors.join(', ')}</div>
                    <div><span class="text-gray-500">Patterns:</span> ${analyzeData.analysis.patterns.join(', ')}</div>
                    <div><span class="text-gray-500">Mood:</span> ${analyzeData.analysis.mood}</div>
                </div>
            `;
            
            // Load generated shader
            if (analyzeData.generated_shader) {
                this.editor.setValue(analyzeData.generated_shader, -1);
                this.runShader();
                this.showToast('Shader generated from image!', 'success');
            }
            
            setTimeout(() => this.closeUploadModal(), 2000);
        } catch (err) {
            this.showToast('Analysis failed', 'error');
        } finally {
            btn.disabled = false;
            btn.innerHTML = 'Analyze & Generate';
        }
    }

    closeUploadModal() {
        document.getElementById('uploadModal').classList.add('hidden');
        document.getElementById('uploadPreview').classList.add('hidden');
        document.getElementById('uploadAnalysis').classList.add('hidden');
        this.currentUpload = null;
    }

    // ==================== UI HELPERS ====================
    searchShaders(query) {
        if (!query) {
            this.renderShaderList();
            return;
        }
        
        const filtered = this.shaders.filter(s => 
            s.name.toLowerCase().includes(query.toLowerCase()) ||
            (s.tags || []).some(t => t.toLowerCase().includes(query.toLowerCase()))
        );
        
        const container = document.getElementById('shaderList');
        container.innerHTML = filtered.map(shader => `
            <div class="shader-card glass rounded-lg p-3 cursor-pointer ${this.currentShader?._id === shader._id ? 'ring-1 ring-indigo-500' : ''}"
                 onclick="app.loadShader('${shader._id}')">
                <div class="flex justify-between items-start mb-1">
                    <h4 class="text-sm font-medium truncate">${shader.name}</h4>
                    <span class="text-xs text-gray-500">${shader.category}</span>
                </div>
                <p class="text-xs text-gray-500 truncate">${shader.description || 'No description'}</p>
            </div>
        `).join('');
    }

    filterCategory(category) {
        document.querySelectorAll('.category-btn').forEach(btn => {
            btn.classList.remove('active', 'bg-indigo-600');
            btn.classList.add('bg-gray-800');
        });
        event.target.classList.add('active', 'bg-indigo-600');
        event.target.classList.remove('bg-gray-800');
        
        if (category === 'all') {
            this.renderShaderList();
        } else {
            const filtered = this.shaders.filter(s => s.category === category);
            const container = document.getElementById('shaderList');
            container.innerHTML = filtered.map(shader => `
                <div class="shader-card glass rounded-lg p-3 cursor-pointer"
                     onclick="app.loadShader('${shader._id}')">
                    <h4 class="text-sm font-medium">${shader.name}</h4>
                    <p class="text-xs text-gray-500">${shader.description || ''}</p>
                </div>
            `).join('');
        }
    }

    switchTab(tab) {
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('border-indigo-500', 'text-white');
            btn.classList.add('border-transparent', 'text-gray-500');
        });
        event.target.classList.add('border-indigo-500', 'text-white');
        event.target.classList.remove('border-transparent', 'text-gray-500');
        
        document.getElementById('propertiesPanel').classList.add('hidden');
        document.getElementById('chatPanel').classList.add('hidden');
        document.getElementById('usersPanel').classList.add('hidden');
        document.getElementById(tab + 'Panel').classList.remove('hidden');
    }

    // ==================== CHAT ====================
    sendChat() {
        const input = document.getElementById('chatInput');
        const message = input.value.trim();
        if (!message) return;
        
        this.socket.emit('chat_message', {
            text: message,
            user: 'User ' + this.socket.id.slice(0, 4),
            sid: this.socket.id
        });
        
        input.value = '';
    }

    addChatMessage(data) {
        const container = document.getElementById('chatMessages');
        const isMe = data.sid === this.socket.id;
        
        container.innerHTML += `
            <div class="flex ${isMe ? 'justify-end' : 'justify-start'}">
                <div class="max-w-[80%] ${isMe ? 'bg-indigo-600' : 'bg-gray-800'} rounded-lg px-3 py-2">
                    <div class="text-xs ${isMe ? 'text-indigo-200' : 'text-gray-400'} mb-0.5">${data.user}</div>
                    <div class="text-sm">${data.text}</div>
                </div>
            </div>
        `;
        
        container.scrollTop = container.scrollHeight;
    }

    // ==================== UTILS ====================
    showToast(message, type = 'info') {
        const container = document.getElementById('toastContainer');
        const colors = {
            success: 'bg-green-600',
            error: 'bg-red-600',
            info: 'bg-indigo-600'
        };
        
        const toast = document.createElement('div');
        toast.className = `${colors[type]} text-white px-4 py-3 rounded-lg shadow-lg text-sm flex items-center gap-2 animate-pulse-glow`;
        toast.innerHTML = `
            <i class="fas fa-${type === 'success' ? 'check' : type === 'error' ? 'exclamation' : 'info'}-circle"></i>
            ${message}
        `;
        
        container.appendChild(toast);
        setTimeout(() => toast.remove(), 3000);
    }

    toggleFullscreen() {
        const canvas = document.getElementById('shaderCanvas');
        if (!document.fullscreenElement) {
            canvas.requestFullscreen();
        } else {
            document.exitFullscreen();
        }
    }

    downloadShader() {
        const code = this.editor.getValue();
        const blob = new Blob([code], { type: 'text/plain' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${this.currentShader?.name || 'shader'}.glsl`;
        a.click();
        URL.revokeObjectURL(url);
    }

    shareShader() {
        if (this.currentShader) {
            const url = `${window.location.origin}?shader=${this.currentShader._id}`;
            navigator.clipboard.writeText(url);
            this.showToast('Link copied to clipboard!', 'success');
        }
    }

    setupEventListeners() {
        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if (e.ctrlKey || e.metaKey) {
                if (e.key === 's') {
                    e.preventDefault();
                    this.saveShader();
                } else if (e.key === 'Enter') {
                    e.preventDefault();
                    this.runShader();
                }
            }
        });
    }
}

// Initialize app
const app = new ShaderAIApp();
