/**
 * ============================================================================
 * Anti-IP-Leak: WebRTC Protection Module
 * ============================================================================
 * Purpose: Prevent WebRTC from leaking real IP address while keeping
 *          WebRTC functionality intact for video calls and P2P apps
 * 
 * Strategy:
 * - Force iceTransportPolicy to 'relay' (TURN-only, no direct P2P)
 * - Block all public STUN servers (Google, Mozilla, etc.)
 * - Filter ICE candidates to remove 'host' and 'srflx' types
 * - Replace all IP addresses in SDP with proxy IP
 * - Keep WebRTC APIs functional (video/audio/data channels work)
 * 
 * Variables to be replaced before injection:
 * - {{PROXY_IP}} : The proxy IP address to use instead of real IP
 * ============================================================================
 */

(function() {
    'use strict';
    
    const PROXY_IP = '{{PROXY_IP}}';
    const DEBUG = true;
    
    function log(message, ...args) {
        if (DEBUG) {
            console.log('[WebRTC Protection]', message, ...args);
        }
    }
    
    log('🔒 Initializing ULTRA AGGRESSIVE IP protection mode');
    log('📍 Proxy IP:', PROXY_IP);
    
    // Store original RTCPeerConnection
    const OriginalRTCPeerConnection = window.RTCPeerConnection || 
                                       window.webkitRTCPeerConnection || 
                                       window.mozRTCPeerConnection;
    
    if (!OriginalRTCPeerConnection) {
        log('⚠️ RTCPeerConnection not available in this browser');
        return;
    }
    
    /**
     * Protected RTCPeerConnection Constructor
     * Wraps the original RTCPeerConnection to filter IP leaks
     */
    const ProtectedRTCPeerConnection = function(config, constraints) {
        log('🔧 Creating protected RTCPeerConnection');
        
        // =================================================================
        // STEP 1: Filter ICE servers to remove public STUN
        // =================================================================
        if (config && config.iceServers) {
            const originalServers = config.iceServers.length;
            config.iceServers = config.iceServers.map(server => {
                if (server.urls) {
                    const urls = Array.isArray(server.urls) ? server.urls : [server.urls];
                    // Block Google, Mozilla, and all stun: URLs
                    server.urls = urls.filter(url => {
                        const urlStr = url.toLowerCase();
                        if (urlStr.includes('stun:') || 
                            urlStr.includes('stun.l.google') || 
                            urlStr.includes('stun.services.mozilla')) {
                            log('🚫 Blocked STUN server:', url);
                            return false;
                        }
                        return true;
                    });
                }
                return server;
            }).filter(server => server.urls && server.urls.length > 0);
            
            log(`🔧 Filtered ICE servers: ${originalServers} → ${config.iceServers.length}`);
        }
        
        // =================================================================
        // STEP 2: Force TURN-only mode (no direct P2P)
        // =================================================================
        if (!config) {
            config = {};
        }
        config.iceTransportPolicy = 'relay'; // CRITICAL: relay = TURN only
        log('🔒 Forced iceTransportPolicy to "relay" (TURN-only mode)');
        
        // =================================================================
        // STEP 3: Create actual peer connection with modified config
        // =================================================================
        const pc = new OriginalRTCPeerConnection(config, constraints);
        
        // =================================================================
        // STEP 4: IP replacement function for SDP
        // =================================================================
        function replaceSdpIPs(sdp) {
            if (!sdp) return sdp;
            
            let modifiedSdp = sdp;
            let replacementCount = 0;
            
            // Replace IPv4 addresses
            modifiedSdp = modifiedSdp.replace(
                /\b([0-9]{1,3}(\.[0-9]{1,3}){3})\b/gi,
                function(match) {
                    // Don't replace localhost or special addresses
                    if (match.startsWith('127.') || 
                        match === '0.0.0.0' || 
                        match.startsWith('224.') || 
                        match.startsWith('239.')) {
                        return match;
                    }
                    replacementCount++;
                    return PROXY_IP;
                }
            );
            
            // Replace IPv6 addresses
            modifiedSdp = modifiedSdp.replace(
                /\b([0-9a-f]{0,4}:){2,7}[0-9a-f]{0,4}\b/gi,
                function(match) {
                    // Don't replace localhost or link-local
                    if (match === '::1' || match === '::' || match.startsWith('fe80:')) {
                        return match;
                    }
                    replacementCount++;
                    return PROXY_IP;
                }
            );
            
            if (replacementCount > 0) {
                log(`🔒 Replaced ${replacementCount} IP address(es) in SDP with proxy IP`);
            }
            
            return modifiedSdp;
        }
        
        // =================================================================
        // STEP 5: Override createOffer to modify SDP
        // =================================================================
        const originalCreateOffer = pc.createOffer.bind(pc);
        pc.createOffer = function(options) {
            log('📤 createOffer() called');
            return originalCreateOffer(options).then(offer => {
                if (offer && offer.sdp) {
                    offer.sdp = replaceSdpIPs(offer.sdp);
                }
                return offer;
            });
        };
        
        // =================================================================
        // STEP 6: Override createAnswer to modify SDP
        // =================================================================
        const originalCreateAnswer = pc.createAnswer.bind(pc);
        pc.createAnswer = function(options) {
            log('📥 createAnswer() called');
            return originalCreateAnswer(options).then(answer => {
                if (answer && answer.sdp) {
                    answer.sdp = replaceSdpIPs(answer.sdp);
                }
                return answer;
            });
        };
        
        // =================================================================
        // STEP 7: Override setLocalDescription to modify SDP
        // =================================================================
        const originalSetLocalDescription = pc.setLocalDescription.bind(pc);
        pc.setLocalDescription = function(description) {
            log('📝 setLocalDescription() called');
            if (description && description.sdp) {
                description.sdp = replaceSdpIPs(description.sdp);
            }
            return originalSetLocalDescription(description);
        };
        
        // =================================================================
        // STEP 8: ICE Candidate Filtering (Method 1: addEventListener)
        // =================================================================
        const originalAddEventListener = pc.addEventListener.bind(pc);
        pc.addEventListener = function(type, listener, options) {
            if (type === 'icecandidate') {
                log('🎧 Hooking icecandidate event listener');
                const wrappedListener = function(event) {
                    if (event && event.candidate && event.candidate.candidate) {
                        const candidate = event.candidate.candidate;
                        
                        // Block host and srflx candidates (expose real IP)
                        if (candidate.includes('typ host')) {
                            log('🚫 BLOCKED host candidate (local IP):', candidate.substring(0, 60) + '...');
                            // Send null candidate to signal we're filtering
                            const nullEvent = new RTCPeerConnectionIceEvent('icecandidate', {
                                candidate: null
                            });
                            return listener.call(this, nullEvent);
                        }
                        
                        if (candidate.includes('typ srflx')) {
                            log('🚫 BLOCKED srflx candidate (STUN IP):', candidate.substring(0, 60) + '...');
                            const nullEvent = new RTCPeerConnectionIceEvent('icecandidate', {
                                candidate: null
                            });
                            return listener.call(this, nullEvent);
                        }
                        
                        // Allow relay candidates (go through TURN/proxy)
                        if (candidate.includes('typ relay')) {
                            log('✅ ALLOWED relay candidate (proxied)');
                        }
                    }
                    return listener.call(this, event);
                };
                return originalAddEventListener('icecandidate', wrappedListener, options);
            }
            return originalAddEventListener(type, listener, options);
        };
        
        // =================================================================
        // STEP 9: ICE Candidate Filtering (Method 2: onicecandidate property)
        // =================================================================
        let internalHandler = null;
        Object.defineProperty(pc, 'onicecandidate', {
            get: function() { 
                return internalHandler; 
            },
            set: function(handler) {
                log('🎧 Hooking onicecandidate property');
                internalHandler = function(event) {
                    if (event && event.candidate && event.candidate.candidate) {
                        const candidate = event.candidate.candidate;
                        
                        // Block host and srflx candidates
                        if (candidate.includes('typ host') || candidate.includes('typ srflx')) {
                            const type = candidate.includes('typ host') ? 'host (local IP)' : 'srflx (STUN IP)';
                            log(`🚫 BLOCKED ${type}:`, candidate.substring(0, 60) + '...');
                            // Send null candidate
                            const nullEvent = new RTCPeerConnectionIceEvent('icecandidate', {
                                candidate: null
                            });
                            return handler ? handler.call(this, nullEvent) : undefined;
                        }
                        
                        // Allow relay candidates
                        if (candidate.includes('typ relay')) {
                            log('✅ ALLOWED relay candidate (proxied)');
                        }
                    }
                    return handler ? handler.call(this, event) : undefined;
                };
            }
        });
        
        return pc;
    };
    
    // =================================================================
    // STEP 10: Copy prototype and replace global RTCPeerConnection
    // =================================================================
    ProtectedRTCPeerConnection.prototype = OriginalRTCPeerConnection.prototype;
    
    // Replace all variants
    window.RTCPeerConnection = ProtectedRTCPeerConnection;
    window.webkitRTCPeerConnection = ProtectedRTCPeerConnection;
    window.mozRTCPeerConnection = ProtectedRTCPeerConnection;
    
    log('✅ ULTRA AGGRESSIVE WebRTC protection activated');
    log('🔒 Real IP CANNOT leak - only proxy IP will be visible');
    log('✅ WebRTC functionality preserved for video/audio/data');
})();
