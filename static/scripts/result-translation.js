// Tamil Translation for Results
const cropTranslations = {
    'rice': 'அரிசி',
    'maize': 'சோளம்',
    'chickpea': 'கொண்டைக்கடலை',
    'kidneybeans': 'ராஜ்மா',
    'pigeonpeas': 'துவரை',
    'mothbeans': 'மொத்த பீன்ஸ்',
    'mungbean': 'பச்சை பயிறு',
    'blackgram': 'உளுந்து',
    'lentil': 'பருப்பு',
    'pomegranate': 'மாதுளை',
    'banana': 'வாழை',
    'mango': 'மாம்பழம்',
    'grapes': 'திராட்சை',
    'watermelon': 'தர்பூசணி',
    'muskmelon': 'முலாம்பழம்',
    'apple': 'ஆப்பிள்',
    'orange': 'ஆரஞ்சு',
    'papaya': 'பப்பாளி',
    'coconut': 'தேங்காய்',
    'cotton': 'பருத்தி',
    'jute': 'சணல்',
    'coffee': 'காபி'
};

// Common agricultural terms translation
const commonTerms = {
    'Crop': 'பயிர்',
    'Disease': 'நோய்',
    'Cause of disease': 'நோயின் காரணம்',
    'How to prevent/cure the disease': 'நோயை எவ்வாறு தடுக்க/குணப்படுத்துவது',
    'The N value': 'நைட்ரஜன் மதிப்பு',
    'The P value': 'பாஸ்பரஸ் மதிப்பு',
    'The K value': 'பொட்டாசியம் மதிப்பு',
    'Please consider the following suggestions': 'பின்வரும் பரிந்துரைகளைக் கவனியுங்கள்',
    'No disease': 'நோய் இல்லை',
    'Don\'t worry. Your crop is healthy. Keep it up !!!': 'கவலைப்பட வேண்டாம். உங்கள் பயிர் ஆரோக்கியமாக உள்ளது. தொடர்ந்து செய்யுங்கள் !!!'
};

function translateCropName(cropName) {
    const lowerCrop = cropName.toLowerCase().trim();
    return cropTranslations[lowerCrop] || cropName;
}

function translateContent(content, targetLang) {
    if (targetLang === 'en') {
        return content; // Return original English content
    }
    
    // For Tamil translation, we'll use a simple approach
    // Replace common terms and crop names
    let translated = content;
    
    // Translate crop names
    Object.keys(cropTranslations).forEach(eng => {
        const regex = new RegExp(`\\b${eng}\\b`, 'gi');
        translated = translated.replace(regex, cropTranslations[eng]);
    });
    
    // Translate common terms
    Object.keys(commonTerms).forEach(term => {
        const regex = new RegExp(term, 'gi');
        translated = translated.replace(regex, commonTerms[term]);
    });
    
    return translated;
}

// Function to translate HTML content
function translateHTMLContent(element, targetLang) {
    if (!element) return;
    
    if (targetLang === 'ta') {
        // Store original content if not already stored
        if (!element.dataset.originalContent) {
            element.dataset.originalContent = element.innerHTML;
        }
        
        // Use Google Translate API or similar service
        // For now, we'll do basic translation
        const originalText = element.dataset.originalContent;
        let translated = translateContent(originalText, targetLang);
        
        // Try to use browser's built-in translation if available
        // Or use a translation service
        element.innerHTML = translated;
    } else {
        // Restore original English content
        if (element.dataset.originalContent) {
            element.innerHTML = element.dataset.originalContent;
        }
    }
}

