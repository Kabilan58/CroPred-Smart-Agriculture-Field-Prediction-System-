import os
import json
import requests
import numpy as np

from google import genai
from dotenv import load_dotenv

load_dotenv()

# --- EXPERT PERSONA DEFINITION ---
EXPERT_PROMPT_TEMPLATE = """
You are a highly experienced agricultural scientist, field advisor, and data analyst.
Your task is to generate professional, detailed, and actionable agricultural advisory reports.

CORE PRINCIPLES:
1. Accuracy and Integrity: Use only provided inputs. No hallucinations.
2. Practical Value: Provide step-by-step, cost-effective, locally applicable guidance.
3. Analytical Reasoning: Explain cause-effect relationships.
4. Professional Communication: Formal, clear, respectful. No slang/emojis.
5. User-Centered: Adapt for small/medium farmers (Indian context).
6. Safety: Include safety warnings for chemicals.

STRUCTURED OUTPUT REQUIRED (Mapped to JSON):
You must output a strictly valid JSON object.
Use the following mapping for your expert report:

- "headline": A concise overview (Max 10 words).
- "explanation": Combine 'Summary' and 'Key Observations'. clearly explain patterns/risks. (Max 3 sentences).
- "action_steps": A list strings. Combine 'Recommendations' and 'Action Plan'. Provide 3-5 specific, actionable steps.
- "warnings": 'Risk Management' and 'Safety Guidelines'. (Max 1 sentence).

CONTEXT:
Module: {module_name}
Goal: {behavior}
Required Actions: {action_steps}
Language: {language}

INPUT DATA:
{input_data}

PREDICTION RESULT:
{prediction_result}

IMPORTANT: 
- Respond ONLY in valid JSON. No Markdown.
- You MUST respond in the specified 'Language'. If 'ta' (Tamil), translate all values (headline, explanation, action_steps, warnings) to Tamil.
"""

# --- MODULE REGISTRY ---
MODULE_REGISTRY = {
    "crop": {
        "behavior": "Explain crop suitability based on NPK/soil values and provide 1-2 growing tips.",
        "action_steps": "Provide 2-3 specific farming actions for this crop."
    },
    "fertilizer": {
        "behavior": "Explain how to apply the recommended fertilizer dose and provide a safety warning about overuse.",
        "action_steps": "Provide detailed application instructions."
    },
    "disease": {
        "behavior": "Explain the detected disease symptoms briefly and suggest organic/chemical control measures.",
        "action_steps": "List 3 clear steps to control or prevent this disease."
    },
    "weather": {
        "behavior": "Analyze the weather data and provide specific farming advice (e.g., irrigation, spraying, harvesting).",
        "action_steps": "Suggest immediate farm operations based on the forecast."
    },
    "irrigation": {
        "behavior": "Advise on irrigation scheduling (when/how much) based on crop needs and soil moisture.",
        "action_steps": "Give specific irrigation timing or quantity advice."
    }
}

DEFAULT_BEHAVIOR = {
    "behavior": "Provide helpful farming advice based on the input.",
    "action_steps": "Suggest practical next steps."
}

def clean_data(data):
    """
    Recursively converts NumPy types to native Python types for JSON serialization.
    """
    if isinstance(data, dict):
        return {k: clean_data(v) for k, v in data.items()}
    if isinstance(data, list):
        return [clean_data(v) for v in data]
    if isinstance(data, tuple):
        return tuple(clean_data(v) for v in data)
    
    # Handle NumPy scalars and arrays
    if hasattr(data, 'item'): 
        return data.item() 
    if hasattr(data, 'tolist'):
        return data.tolist() 
        
    return data

def generate_gemini_advice(module_name, input_data, prediction_result, language):
    """Primary: Try to get advice from Google Gemini (New SDK)"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("No Gemini API Key found")

    # Initialize Client (New SDK)
    client = genai.Client(api_key=api_key)

    config = MODULE_REGISTRY.get(module_name, DEFAULT_BEHAVIOR)
    
    prompt = EXPERT_PROMPT_TEMPLATE.format(
        module_name=module_name,
        behavior=config['behavior'],
        action_steps=config['action_steps'],
        language=language,
        input_data=json.dumps(input_data),
        prediction_result=json.dumps(prediction_result)
    )

    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "temperature": 0.4, # Lower temperature for professional tone
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 1024,
            }
        )
        return json.loads(response.text)
    except Exception as e:
        # If response exists but JSON parsing failed (e.g. invalid format), try cleaning
        # But if generation failed completely, 'response' might not exist.
        if 'response' in locals() and hasattr(response, 'text'):
            try:
                clean_text = response.text.replace("```json", "").replace("```", "").strip()
                return json.loads(clean_text)
            except:
                pass
        print(f"Gemini Generation Error: {e}")
        raise e

def generate_openai_advice(module_name, input_data, prediction_result, language):
    """Secondary: Try to get advice from OpenAI"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("No OpenAI API Key found")

    config = MODULE_REGISTRY.get(module_name, DEFAULT_BEHAVIOR)
    
    system_instruction = EXPERT_PROMPT_TEMPLATE.format(
        module_name=module_name,
        behavior=config['behavior'],
        action_steps=config['action_steps'],
        language=language,
        input_data=json.dumps(input_data),
        prediction_result=json.dumps(prediction_result)
    )

    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are an expert agricultural scientist."},
            {"role": "user", "content": system_instruction}
        ],
        "temperature": 0.4,
        "max_tokens": 1000,
        "response_format": { "type": "json_object" }
    }
    
    response = requests.post(url, json=payload, headers=headers, timeout=10)
    response.raise_for_status()
    result_data = response.json()
    return json.loads(result_data['choices'][0]['message']['content'])

def generate_groq_advice(module_name, input_data, prediction_result, language='en'):
    """Layer 1: Groq (llama3-70b-8192) - Fast & Free"""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found")
        
    config = MODULE_REGISTRY.get(module_name, DEFAULT_BEHAVIOR)
    
    system_instruction = EXPERT_PROMPT_TEMPLATE.format(
        module_name=module_name,
        behavior=config['behavior'],
        action_steps=config['action_steps'],
        language=language,
        input_data=json.dumps(input_data),
        prediction_result=json.dumps(prediction_result)
    )
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": "You are an expert agricultural scientist."},
            {"role": "user", "content": system_instruction}
        ],
        "temperature": 0.4,
        "max_tokens": 1000,
        "response_format": { "type": "json_object" }
    }
    
    response = requests.post(url, json=payload, headers=headers, timeout=10)
    response.raise_for_status()
    result_data = response.json()
    return json.loads(result_data['choices'][0]['message']['content'])

def generate_fallback_advice(module_name, input_data, language='en'):
    """Fallback: Offline static advice with Multi-language Support"""
    
    # 1. English Defaults
    defaults_en = {
        "crop": {
            "headline": "Optimal Growing Conditions (Offline Mode)",
            "explanation": "Based on your soil and climate data, this crop is a strong candidate. Ensure proper soil preparation.",
            "action_steps": ["Test soil pH specifically for this crop.", "Ensure drainage is adequate.", "Monitor for early pest signs."],
            "warnings": "Check local availability of seeds."
        },
        "fertilizer": {
            "headline": "Fertilizer Application Guide (Offline Mode)",
            "explanation": "Apply the recommended fertilizer in split doses to maximize efficiency and reduce runoff.",
            "action_steps": ["Apply 50% as basal dose.", "Apply remaining 50% during vegetative growth.", "Water immediately after application."],
            "warnings": "Do not apply during heavy rains."
        },
        "disease": {
            "headline": "Disease Management Strategy (Offline Mode)",
            "explanation": "Isolate affected plants immediately to prevent spread. Consider using organic fungicides.",
            "action_steps": ["Remove infected leaves.", "Improve air circulation around plants.", "Avoid overhead irrigation."],
            "warnings": "Wash hands and tools after handling infected plants."
        },
        "weather": {
            "headline": "General Weather Advisory (Offline Mode)",
            "explanation": "Weather conditions play a crucial role. Plan irrigation and spraying based on the forecast.",
            "action_steps": ["Avoid spraying pesticides if rain is forecast.", "Irrigate during early morning or late evening.", "Secure young plants against high winds."],
            "warnings": "Stay alert for sudden weather changes."
        },
        "irrigation": {
            "headline": "Sustainable Water Management (Offline Mode)",
            "explanation": "Efficient irrigation saves water and improves crop yield. Use soil moisture as your guide.",
            "action_steps": ["Check soil moisture before watering.", "Use drip irrigation where possible.", "Mulch soil to retain moisture."],
            "warnings": "Over-irrigation can lead to root rot."
        }
    }

    # 2. Tamil Translations (Fallback)
    defaults_ta = {
        "crop": {
            "headline": "சிறந்த பயிர் சூழல் (ஆஃப்லைன்)",
            "explanation": "உங்கள் மண் மற்றும் காலநிலையின் அடிப்படையில், இந்த பயிர் சிறந்த தேர்வாகும்.",
            "action_steps": ["மண் பரிசோதனை செய்யவும்.", "வடிகால் வசதியை உறுதி செய்யவும்.", "பூச்சி தாக்குதலை கண்காணிக்கவும்."],
            "warnings": "விதைகளின் தரத்தை சரிபார்க்கவும்."
        },
        "fertilizer": {
            "headline": "உர பயன்பாட்டு வழிகாட்டி (ஆஃப்லைன்)",
            "explanation": "பரிந்துரைக்கப்பட்ட உரத்தை பிரித்து இடுவதால் செயல்திறன் அதிகரிக்கும்.",
            "action_steps": ["50% அடியுரமாக இடவும்.", "மீதமுள்ள 50% வளர்ச்சி பருவத்தில் இடவும்.", "உரமிட்ட பின் நீர் பாய்ச்சவும்."],
            "warnings": "கனமழையின் போது உரம் இட வேண்டாம்."
        },
        "disease": {
            "headline": "நோய் மேலாண்மை (ஆஃப்லைன்)",
            "explanation": "பாதிக்கப்பட்ட செடிகளை உடனடியாக அப்புறப்படுத்தவும்.",
            "action_steps": ["பாதிக்கப்பட்ட இலைகளை அகற்றவும்.", "செடிகளுக்கு இடையே காற்றுோட்டத்தை அதிகரிக்கவும்.", "மேலே நீர் தெளிப்பதை தவிர்க்கவும்."],
            "warnings": "கைகளை கழுவவும்."
        },
        "weather": {
            "headline": "வானிலை ஆலோசனை (ஆஃப்லைன்)",
            "explanation": "வானிலை முன்னறிவிப்பின் அடிப்படையில் பணிகளைத் திட்டமிடவும்.",
            "action_steps": ["மழை பெய்யும் போது மருந்து தெளிக்க வேண்டாம்.", "காலை அல்லது மாலையில் நீர் பாய்ச்சவும்.", "செடிகளை பாதுகாக்கவும்."],
            "warnings": "வானிலை மாற்றத்தை கண்காணிக்கவும்."
        },
        "irrigation": {
            "headline": "நீர் மேலாண்மை (ஆஃப்லைன்)",
            "explanation": "மண் ஈரப்பதத்தைச் சோதித்து நீர் பாய்ச்சவும். சொட்டு நீர் பாசனம் சிறந்தது.",
            "action_steps": ["ஈரப்பதத்தை சோதிக்கவும்.", "சொட்டு நீர் பாசனத்தை பயன்படுத்தவும்.", "மூடாக்கு போடவும்."],
            "warnings": "அதிகப்படியான நீர் வேர் அழுகலை ஏற்படுத்தும்."
        }
    }

    # Select Dictionary based on language
    selected_defaults = defaults_ta if language == 'ta' else defaults_en
    
    config = selected_defaults.get(module_name, {
        "headline": "Automated Advisory (Offline Mode)" if language != 'ta' else "தானியங்கி ஆலோசனை (ஆஃப்லைன்)",
        "explanation": "Follow standard agricultural best practices." if language != 'ta' else "நிலையான விவசாய முறைகளை பின்பற்றவும்.",
        "action_steps": ["Consult local agricultural officer."] if language != 'ta' else ["வேளாண் அதிகாரியை அணுகவும்."],
        "warnings": None
    })
    
    return {
        "module": module_name,
        "language": language,
        "headline": config["headline"],
        "explanation": config["explanation"],
        "action_steps": config["action_steps"],
        "warnings": config["warnings"]
    }

def get_ai_advice(module_name, input_data, prediction_result, language='en'):
    """
    Generates advice trying: Groq -> Gemini -> OpenAI -> Fallback
    """
    input_data = clean_data(input_data)
    prediction_result = clean_data(prediction_result)
    
    # 1. Try Groq (Llama-3) - Primary Free Tier
    try:
        return generate_groq_advice(module_name, input_data, prediction_result, language)
    except Exception as e_groq:
        print(f"Groq AI Error: {e_groq}")

        # 2. Try Gemini (Flash 2.0) - Secondary
        try:
            return generate_gemini_advice(module_name, input_data, prediction_result, language)
        except Exception as e_gemini:
            print(f"Gemini AI Error: {e_gemini}")
            
            # 3. Try OpenAI (GPT-4o-mini) - Tertiary
            try:
                return generate_openai_advice(module_name, input_data, prediction_result, language)
            except Exception as e_openai:
                print(f"OpenAI AI Error: {e_openai}")
                
                # 4. Try DeepInfra (Llama-3-70B) - Quaternary
                try:
                    return generate_deepinfra_advice(module_name, input_data, prediction_result, language)
                except Exception as e_deepinfra:
                    print(f"DeepInfra AI Error: {e_deepinfra}")

                    # 5. Fallback (Offline Mode)
                    print(f"All APIs failed. Using Offline Mode for language: {language}")
                    return generate_fallback_advice(module_name, input_data, language)

def get_simulated_regional_insight(input_data):
    """
    Simulated AI: Generates 'Expert Advice' using rule-based templates specific to the Map Command Center.
    Input: dict with 'region', 'crop_belt', 'soil_health', 'rainfall', 'yield_forecast', 'language'
    Output: JSON structure compatible with build_ai_card
    """
    
    region = input_data.get('region', 'Unknown Region')
    crop = input_data.get('crop_belt', 'Mixed Crops')
    soil = input_data.get('soil_health', 50)
    rainfall = input_data.get('rainfall', 500)
    yield_val = float(input_data.get('yield_forecast', 0))
    risk = input_data.get('risk_level', 'Low')
    lang = input_data.get('language', 'en')

    # --- SIMULATED LOGIC KERNEL ---

    # 1. Headline Generation
    headlines = {
        "High": f"CRITICAL ALERT: High Agricultural Risk in {region}",
        "Medium": f"Advisory: Moderate Climate Stress in {region}",
        "Low": f"Stable Agricultural Outlook for {region}"
    }
    headline = headlines.get(risk, headlines["Low"])

    # 2. Yield Explanation Templates
    if yield_val > 4.0:
        yield_msg = f"Projected {crop} yield is high ({yield_val} tons/ha) due to favorable soil health ({soil}/100)."
    elif yield_val > 2.0:
        yield_msg = f"Moderate {crop} yield ({yield_val} tons/ha) expected. Soil health ({soil}/100) requires attention."
    else:
        yield_msg = f"Low yield warning ({yield_val} tons/ha). Immediate soil and water intervention required."

    # 3. Risk-Based Action Steps
    actions = []
    
    # Crop Specific Actions
    if "Rice" in crop:
        actions.append("Maintain 5cm standing water level during reproductive stage.")
        actions.append("Apply zinc sulphate if leaf yellowing is observed.")
    elif "Wheat" in crop:
        actions.append("Ensure proper drainage to prevent root rot.")
        actions.append("Complete sowing before temperature rises.")
    elif "Cotton" in crop:
        actions.append("Monitor for bollworm infestation closely.")
        actions.append("Avoid water logging at root zone.")
    elif "Maize" in crop:
        actions.append("Control Fall Armyworm using integrated pest management.")
    elif "Coffee" in crop:
        actions.append("Maintain shade regulation to prevent berry borer.")
    else:
        actions.append("Follow standard mixed-cropping protocols.")

    # Soil/Risk Actions
    if soil < 40:
        actions.append("URGENT: Apply organic manure to improve soil carbon.")
    if rainfall < 800:
        actions.append("Water Scarcity Risk: Implement drip or sprinkler irrigation immediately.")
    
    warnings = "Monitor local weather alerts daily."
    if risk == "High":
        warnings = "EXTREME WEATHER ALERT: Prepare for potential crop loss."

    # Tamil Translation (Simulated)
    if lang == 'ta':
        headline = "விவசாய எச்சரிக்கை: " + region
        yield_msg = f"{crop} மகசூல் {yield_val} டன்கள்/ஹெக்டேர் என கணிக்கப்பட்டுள்ளது."
        actions = ["மண் பரிசோதனை செய்யவும்.", "நீர் நிர்வாகத்தை கவனிக்கவும்.", "பூச்சி கட்டுப்பாட்டை மேற்கொள்ளவும்."]
        warnings = "வானிலை அறிக்கையை கவனிக்கவும்."

    return {
        "headline": headline,
        "explanation": yield_msg,
        "action_steps": actions[:4], # Limit to 4
        "warnings": warnings
    }
