// Tamil Translation System
const translations = {
    en: {
        cropTitle: "You should grow",
        cropInFarm: "in your farm",
        fertilizerTitle: "Fertilizer Recommendation",
        diseaseTitle: "Disease Detection Result",
        translateTo: "தமிழ்",
        translateBack: "English"
    },
    ta: {
        cropTitle: "நீங்கள் வளர்க்க வேண்டும்",
        cropInFarm: "உங்கள் பண்ணையில்",
        fertilizerTitle: "உர பரிந்துரை",
        diseaseTitle: "நோய் கண்டறிதல் முடிவு",
        translateTo: "English",
        translateBack: "தமிழ்"
    }
};

let currentLang = 'en';

function toggleLanguage() {
    currentLang = currentLang === 'en' ? 'ta' : 'en';
    applyTranslation();
    updateButtonText();
}

function applyTranslation() {
    const elements = document.querySelectorAll('[data-translate]');
    elements.forEach(element => {
        const key = element.getAttribute('data-translate');
        if (translations[currentLang][key]) {
            element.textContent = translations[currentLang][key];
        }
    });
}

function updateButtonText() {
    const button = document.getElementById('tamil-translate-btn');
    if (button) {
        button.innerHTML = currentLang === 'en' 
            ? '<span style="font-size: 18px;">தமிழ்</span>' 
            : '<span style="font-size: 18px;">English</span>';
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    updateButtonText();
});

