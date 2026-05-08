/**
 * Global Voice Input Handler (Enhanced)
 * Automatically adds microphone buttons to supported input fields.
 * Uses Web Speech API for speech-to-text.
 * Features:
 * - Smart number parsing (words to digits)
 * - Auto-attach to relevant inputs
 * - Visual feedback
 */

class VoiceInputHandler {
    constructor() {
        this.recognition = null;
        this.isListening = false;
        this.currentInput = null;
        this.currentBtn = null;
        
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

        // Target generic inputs + specific app classes
        // We look for typical text/number inputs and textareas
        // Excluding hidden, file, and specific exclusions
        const selector = 'input[type="text"], input[type="number"], input[type="search"], textarea, .form-control-modern, .irr-input';
        
        const inputs = document.querySelectorAll(selector);
        
        inputs.forEach(input => {
            // Skip invalid types or already attached
            if (input.type === 'hidden' || input.type === 'file' || input.type === 'checkbox' || input.type === 'radio') return;
            if (input.classList.contains('no-voice')) return;
            if (input.dataset.voiceAttached) return;
            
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
                color: #6c757d; /* Muted gray default */
                font-size: 1.1rem;
                transition: all 0.2s ease;
                z-index: 10;
                padding: 5px;
                line-height: 1;
            }
            .voice-mic-btn:hover {
                color: #28a745; /* Green on hover */
                transform: translateY(-50%) scale(1.1);
            }
            .voice-mic-btn.listening {
                color: #dc3545; /* Red when listening */
                animation: voice-pulse 1.5s infinite;
            }
            /* Adjust padding of input to not hide text behind mic */
            .voice-padded-input {
                padding-right: 40px !important;
            }
            
            @keyframes voice-pulse {
                0% { transform: translateY(-50%) scale(1); opacity: 1; }
                50% { transform: translateY(-50%) scale(1.2); opacity: 0.7; }
                100% { transform: translateY(-50%) scale(1); opacity: 1; }
            }
        `;
        document.head.appendChild(style);
    }

    attachMicrophone(input) {
        // We need a wrapper to position the mic button absolute to the input
        // Check if parent is suitable or create a new wrapper
        
        // 1. Create wrapper
        const wrapper = document.createElement('div');
        wrapper.className = 'voice-input-wrapper';
        
        // 2. Insert wrapper before input
        input.parentNode.insertBefore(wrapper, input);
        
        // 3. Move input into wrapper
        wrapper.appendChild(input);
        
        // 4. Add padding class
        input.classList.add('voice-padded-input');

        // 5. Create Button
        const btn = document.createElement('span'); // span acts as button here to avoid form submit issues
        btn.className = 'voice-mic-btn';
        btn.innerHTML = '<i class="fa fa-microphone"></i>';
        btn.title = "Speak to input";
        btn.role = "button";
        
        btn.onclick = (e) => {
            e.preventDefault();
            e.stopPropagation();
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
        console.log("Voice Input Recieved:", transcript);
        
        if (this.currentInput) {
            let val = transcript;
            
            // Smart Number Parsing
            if (this.currentInput.type === 'number') {
                val = this.parseNumber(transcript);
            }
            
            // Set value if we got something
            // (We assign even if it's text to a number input, the browser might reject it, but that's expected behavior if user spoke nonsense)
            if (val !== null && val !== '') {
                this.currentInput.value = val;
                
                // Trigger events for frameworks (React/Vue/Vanilla listeners)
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
        // Clean text
        let clean = text.toLowerCase().trim();
        
        // 1. Check if it's already mixed digits "50 kg" -> "50"
        // Regex to extract first number sequence found
        const digitMatch = clean.match(/(\d+([\.,]\d+)?)/);
        if (digitMatch) {
            // If we found digits, trust them over words usually
            return digitMatch[0].replace(',', '');
        }

        // 2. English Number Words Map
        const numMap = {
            'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4,
            'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9,
            'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13,
            'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17,
            'eighteen': 18, 'nineteen': 19, 'twenty': 20,
            'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60,
            'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100,
            'thousand': 1000, 'k': 1000, 'lakh': 100000, 'million': 1000000
        };
        
        // Single word match (e.g., "three")
        if (numMap[clean] !== undefined) return numMap[clean];

        // Complex parsing (e.g., "three thousand five hundred")
        const parts = clean.replace(/-/g, ' ').split(/\s+/);
        let total = 0;
        let current = 0;
        let validParse = false;

        for (let word of parts) {
            let val = numMap[word];
            if (val !== undefined) {
                validParse = true;
                if (val === 100) {
                    current *= 100;
                } else if (val >= 1000) {
                    total += current * val;
                    current = 0;
                } else {
                    current += val;
                }
            } else if (!isNaN(parseFloat(word))) {
                 // Handle mixed like "3 thousand"
                 validParse = true;
                 current += parseFloat(word);
            }
        }
        
        if(validParse) {
            return total + current;
        }

        return text; // Return original if parsing fails
    }
}

// Initialize on DOM Ready
document.addEventListener('DOMContentLoaded', () => {
    const voiceHandler = new VoiceInputHandler();
    voiceHandler.init();
});
