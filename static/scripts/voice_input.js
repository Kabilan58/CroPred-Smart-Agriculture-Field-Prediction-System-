/**
 * Global Voice Input Handler
 * Automatically adds microphone buttons to supported input fields.
 * Uses Web Speech API for speech-to-text.
 */

class VoiceInputHandler {
    constructor() {
        this.recognition = null;
        this.isListening = false;
        this.currentInput = null;
        
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.recognition = new SpeechRecognition();
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = 'en-US';
            
            this.recognition.onresult = (event) => this.handleResult(event);
            this.recognition.onerror = (event) => this.handleError(event);
            this.recognition.onend = () => this.handleEnd();
        } else {
            console.warn("Web Speech API not supported in this browser.");
        }
    }

    init() {
        if (!this.recognition) return;

        // Target inputs: specific classes or types
        // We target form-control-modern (crop/fert), irr-input (irrigation), form-control (open ideas)
        const selectors = [
            'input.form-control-modern', 
            'input.irr-input', 
            'input.form-control', 
            'textarea.form-control'
        ];
        
        const inputs = document.querySelectorAll(selectors.join(','));
        
        inputs.forEach(input => {
            // Skip file inputs, hidden inputs, or if already attached
            if (input.type === 'file' || input.type === 'hidden' || input.dataset.voiceAttached) return;
            
            this.attachMicrophone(input);
            input.dataset.voiceAttached = "true";
        });
        
        // Inject Styles
        this.injectStyles();
    }

    injectStyles() {
        const styleId = 'voice-input-styles';
        if (document.getElementById(styleId)) return;
        
        const style = document.createElement('style');
        style.id = styleId;
        style.textContent = `
            .voice-input-wrapper {
                position: relative;
                display: block; /* Wrappers usually block */
                width: 100%;
            }
            .voice-mic-btn {
                position: absolute;
                right: 10px;
                top: 50%;
                transform: translateY(-50%);
                background: transparent;
                border: none;
                cursor: pointer;
                color: #6c757d;
                font-size: 1.1rem;
                transition: color 0.2s;
                z-index: 10;
                padding: 5px;
            }
            .voice-mic-btn:hover {
                color: #28a745;
            }
            .voice-mic-btn.listening {
                color: #dc3545;
                animation: voice-pulse 1.5s infinite;
            }
            @keyframes voice-pulse {
                0% { transform: translateY(-50%) scale(1); opacity: 1; }
                50% { transform: translateY(-50%) scale(1.2); opacity: 0.7; }
                100% { transform: translateY(-50%) scale(1); opacity: 1; }
            }
            /* Adjust padding of input to not hide text behind mic */
            .voice-padded-input {
                padding-right: 40px !important;
            }
        `;
        document.head.appendChild(style);
    }

    attachMicrophone(input) {
        // Wrap input to position mic relatively
        // Note: Using a wrapper might break some layouts if they depend on strict parent-child structure (like flex groups).
        // Let's try to verify if we can just position absolute relative to current parent if parent is relative.
        // Safer approach: Check if parent is suitable, else wrap. 
        // For 'form-group' or 'col-md-x' styles, wrapping input *might* be safe if the wrapper takes w-100.
        
        const wrapper = document.createElement('div');
        wrapper.className = 'voice-input-wrapper';
        
        // Insert wrapper before input
        input.parentNode.insertBefore(wrapper, input);
        
        // Move input into wrapper
        wrapper.appendChild(input);
        
        // Add padding to input
        input.classList.add('voice-padded-input');

        // Create Button
        const btn = document.createElement('button');
        btn.type = 'button'; // Prevent form submit
        btn.className = 'voice-mic-btn';
        btn.innerHTML = '<i class="fa fa-microphone"></i>';
        btn.title = "Speak to input";
        
        btn.onclick = (e) => {
            e.preventDefault(); // crucial
            this.toggleListen(btn, input);
        };
        
        wrapper.appendChild(btn);
    }

    toggleListen(btn, input) {
        if (this.isListening) {
            this.recognition.stop();
            return;
        }

        this.currentInput = input;
        this.currentBtn = btn;
        this.recognition.start();
        
        btn.classList.add('listening');
        this.isListening = true;
    }

    handleResult(event) {
        const transcript = event.results[0][0].transcript;
        console.log("Voice Input:", transcript);
        
        if (this.currentInput) {
            let val = transcript;
            
            // If input is number, try to parse
            if (this.currentInput.type === 'number') {
                val = this.parseNumber(transcript);
            }
            
            // If valid number or text, set it
            if (val !== null) {
                this.currentInput.value = val;
                // Trigger change event for any listeners (calculations etc)
                this.currentInput.dispatchEvent(new Event('change', { bubbles: true }));
                this.currentInput.dispatchEvent(new Event('input', { bubbles: true }));
            }
        }
    }

    handleError(event) {
         console.error("Voice Error:", event.error);
         this.cleanup();
    }

    handleEnd() {
        this.cleanup();
    }

    cleanup() {
        this.isListening = false;
        if (this.currentBtn) {
            this.currentBtn.classList.remove('listening');
            this.currentBtn = null;
        }
        this.currentInput = null;
    }

    parseNumber(text) {
        text = text.toLowerCase().trim();
        
        // 1. Check if it's already a number "50"
        if (!isNaN(text)) return text;

        // 2. Map word numbers
        const numMap = {
            'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4,
            'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9,
            'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13,
            'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17,
            'eighteen': 18, 'nineteen': 19, 'twenty': 20,
            'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60,
            'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100
        };
        
        if (numMap[text] !== undefined) return numMap[text];
        
        // Simple heuristic for "twenty five" -> 25
        // This is a basic parser. For complex numbers, a library is better, 
        // but for now we handle 2-word numbers (e.g. "fifty five").
        const parts = text.split(' ');
        if (parts.length === 2) {
            const tens = numMap[parts[0]];
            const ones = numMap[parts[1]];
            if (tens !== undefined && ones !== undefined) {
                return tens + ones;
            }
        }

        // Return raw text if parsing fails (input might reject it if type=number, but that's browser behavior)
        // Or return null to modify nothing?
        // Let's try to return generic text, maybe the browser handles "50" from string "50".
        
        return text.replace(/[^0-9.]/g, ''); // aggressive strip if number required? 
        // If the user says "fifty", replace gives empty. 
        // If custom parsing failed, let's just return nothing or try to preserve if it looks numeric.
    }
}

// Initialize on load
document.addEventListener('DOMContentLoaded', () => {
    const voiceHandler = new VoiceInputHandler();
    voiceHandler.init();
});
