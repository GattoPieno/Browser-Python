/**
 * Real-time Browser Action Recorder with XPath
 * Captures user actions and sends to WebSocket server instantly
 */

class RealtimeBrowserRecorder {
    constructor(wsUrl = 'ws://localhost:8765') {
        this.wsUrl = wsUrl;
        this.ws = null;
        this.isRecording = false;
        this.isConnected = false;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
        this.reconnectDelay = 2000;
        
        this.init();
    }
    
    /**
     * Initialize WebSocket connection
     */
    init() {
        try {
            this.ws = new WebSocket(this.wsUrl);
            
            this.ws.onopen = () => {
                console.log('✅ Connected to recording server');
                this.isConnected = true;
                this.reconnectAttempts = 0;
                this.showNotification('🔗 Connected to server', 'success');
            };
            
            this.ws.onclose = () => {
                console.log('❌ Disconnected from recording server');
                this.isConnected = false;
                this.attemptReconnect();
            };
            
            this.ws.onerror = (error) => {
                console.error('⚠️ WebSocket error:', error);
                this.showNotification('⚠️ Connection error', 'error');
            };
            
            this.ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                this.handleServerMessage(data);
            };
            
        } catch (error) {
            console.error('Failed to initialize WebSocket:', error);
            this.attemptReconnect();
        }
    }
    
    /**
     * Attempt to reconnect to server
     */
    attemptReconnect() {
        if (this.reconnectAttempts < this.maxReconnectAttempts) {
            this.reconnectAttempts++;
            console.log(`🔄 Reconnecting... (${this.reconnectAttempts}/${this.maxReconnectAttempts})`);
            setTimeout(() => this.init(), this.reconnectDelay);
        } else {
            console.error('❌ Max reconnection attempts reached');
            this.showNotification('❌ Cannot connect to server', 'error');
        }
    }
    
    /**
     * Handle messages from server
     */
    handleServerMessage(data) {
        console.log('📨 Server message:', data);
        
        switch(data.type) {
            case 'recording_started':
                console.log('🔴 Recording started');
                this.showNotification('🔴 Recording started', 'info');
                break;
            case 'recording_stopped':
                console.log('⏹️ Recording stopped');
                this.showNotification('⏹️ Recording stopped', 'info');
                break;
            case 'pong':
                console.log('🏓 Pong received');
                break;
        }
    }
    
    /**
     * Generate optimized XPath for element
     */
    getXPath(element) {
        if (!element || element.nodeType !== Node.ELEMENT_NODE) {
            return null;
        }
        
        // Use ID if available (most stable)
        if (element.id) {
            return `//*[@id="${element.id}"]`;
        }
        
        // Build path with optimization
        const parts = [];
        let current = element;
        
        while (current && current.nodeType === Node.ELEMENT_NODE) {
            let selector = current.tagName.toLowerCase();
            
            // Add unique attributes
            if (current.hasAttribute('name')) {
                selector += `[@name="${current.getAttribute('name')}"]`;
                parts.unshift(selector);
                break; // Name is often unique enough
            } else if (current.hasAttribute('class')) {
                const classes = Array.from(current.classList)
                    .filter(c => !c.includes('hover') && !c.includes('active') && !c.includes('focus'))
                    .slice(0, 2) // Limit to 2 most relevant classes
                    .join('.');
                if (classes) {
                    selector += `[@class="${classes}"]`;
                }
            }
            
            // Add position if needed for disambiguation
            if (current.parentNode) {
                const siblings = Array.from(current.parentNode.children)
                    .filter(el => el.tagName === current.tagName);
                if (siblings.length > 1) {
                    const index = siblings.indexOf(current) + 1;
                    selector += `[${index}]`;
                }
            }
            
            parts.unshift(selector);
            current = current.parentNode;
            
            // Stop at body or meaningful container
            if (!current || current.tagName === 'BODY') {
                break;
            }
        }
        
        return '//' + parts.join('/');
    }
    
    /**
     * Get element text content (first 50 chars)
     */
    getElementText(element) {
        const text = element.innerText || element.textContent || '';
        return text.trim().substring(0, 50);
    }
    
    /**
     * Get element attributes
     */
    getElementAttributes(element) {
        const attrs = {};
        ['id', 'name', 'class', 'type', 'value', 'placeholder', 'href', 'src'].forEach(attr => {
            if (element.hasAttribute(attr)) {
                attrs[attr] = element.getAttribute(attr);
            }
        });
        return attrs;
    }
    
    /**
     * Send action to server
     */
    sendAction(actionData) {
        if (!this.isConnected || !this.isRecording) {
            return;
        }
        
        const message = {
            type: 'action',
            data: {
                ...actionData,
                timestamp: new Date().toISOString(),
                url: window.location.href,
                page_title: document.title
            }
        };
        
        try {
            this.ws.send(JSON.stringify(message));
            console.log('📤 Action sent:', actionData.action_type);
        } catch (error) {
            console.error('Failed to send action:', error);
        }
    }
    
    /**
     * Start recording
     */
    startRecording() {
        if (this.isRecording) {
            console.warn('Already recording');
            return;
        }
        
        this.isRecording = true;
        
        // Send start signal
        if (this.isConnected) {
            this.ws.send(JSON.stringify({ type: 'start_recording' }));
        }
        
        // Attach event listeners
        this.attachListeners();
        
        console.log('🔴 Recording started');
        this.showNotification('🔴 Recording started', 'success');
    }
    
    /**
     * Stop recording
     */
    stopRecording() {
        if (!this.isRecording) {
            return;
        }
        
        this.isRecording = false;
        
        // Send stop signal
        if (this.isConnected) {
            this.ws.send(JSON.stringify({ type: 'stop_recording' }));
        }
        
        // Remove event listeners
        this.detachListeners();
        
        console.log('⏹️ Recording stopped');
        this.showNotification('⏹️ Recording stopped', 'info');
    }
    
    /**
     * Attach event listeners
     */
    attachListeners() {
        // Click events
        this.clickHandler = (e) => {
            if (e.target.closest('.recording-overlay')) return; // Ignore overlay clicks
            
            const xpath = this.getXPath(e.target);
            if (!xpath) return;
            
            this.sendAction({
                action_type: 'click',
                xpath: xpath,
                selector: this.getSimpleSelector(e.target),
                element_text: this.getElementText(e.target),
                attributes: this.getElementAttributes(e.target),
                coordinates: { x: e.clientX, y: e.clientY },
                tag_name: e.target.tagName.toLowerCase()
            });
        };
        
        // Input events (typing)
        this.inputHandler = (e) => {
            const xpath = this.getXPath(e.target);
            if (!xpath) return;
            
            this.sendAction({
                action_type: 'input',
                xpath: xpath,
                selector: this.getSimpleSelector(e.target),
                value: e.target.value,
                attributes: this.getElementAttributes(e.target),
                tag_name: e.target.tagName.toLowerCase()
            });
        };
        
        // Select/dropdown changes
        this.changeHandler = (e) => {
            if (e.target.tagName === 'SELECT') {
                const xpath = this.getXPath(e.target);
                if (!xpath) return;
                
                this.sendAction({
                    action_type: 'select',
                    xpath: xpath,
                    selector: this.getSimpleSelector(e.target),
                    value: e.target.value,
                    selected_text: e.target.options[e.target.selectedIndex]?.text,
                    attributes: this.getElementAttributes(e.target)
                });
            }
        };
        
        // Navigation
        this.beforeUnloadHandler = () => {
            this.sendAction({
                action_type: 'navigate',
                xpath: null,
                from_url: window.location.href
            });
        };
        
        document.addEventListener('click', this.clickHandler, true);
        document.addEventListener('input', this.inputHandler, true);
        document.addEventListener('change', this.changeHandler, true);
        window.addEventListener('beforeunload', this.beforeUnloadHandler);
        
        console.log('✅ Event listeners attached');
    }
    
    /**
     * Detach event listeners
     */
    detachListeners() {
        document.removeEventListener('click', this.clickHandler, true);
        document.removeEventListener('input', this.inputHandler, true);
        document.removeEventListener('change', this.changeHandler, true);
        window.removeEventListener('beforeunload', this.beforeUnloadHandler);
        
        console.log('✅ Event listeners detached');
    }
    
    /**
     * Get simple CSS selector (fallback)
     */
    getSimpleSelector(element) {
        if (element.id) return `#${element.id}`;
        if (element.className) {
            const classes = Array.from(element.classList).slice(0, 2).join('.');
            return `${element.tagName.toLowerCase()}.${classes}`;
        }
        return element.tagName.toLowerCase();
    }
    
    /**
     * Show notification overlay
     */
    showNotification(message, type = 'info') {
        const overlay = document.createElement('div');
        overlay.className = 'recording-notification';
        overlay.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'success' ? '#10B981' : type === 'error' ? '#EF4444' : '#3B82F6'};
            color: white;
            padding: 12px 20px;
            border-radius: 8px;
            font-family: 'Segoe UI', sans-serif;
            font-weight: 600;
            font-size: 14px;
            z-index: 999999;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            animation: slideIn 0.3s ease-out;
        `;
        overlay.textContent = message;
        
        document.body.appendChild(overlay);
        
        setTimeout(() => {
            overlay.style.animation = 'slideOut 0.3s ease-out';
            setTimeout(() => overlay.remove(), 300);
        }, 3000);
    }
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(400px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(400px); opacity: 0; }
    }
`;
document.head.appendChild(style);

// Initialize recorder
window.realtimeRecorder = new RealtimeBrowserRecorder();

console.log('🎬 Real-time Browser Recorder loaded!');
console.log('Use: window.realtimeRecorder.startRecording() to begin');
console.log('Use: window.realtimeRecorder.stopRecording() to end');
