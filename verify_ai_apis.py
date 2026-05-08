
import os
import json
import requests
from google import genai
from dotenv import load_dotenv

load_dotenv()

def test_groq():
    print("\n--- Testing Groq API ---")
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("❌ GROQ_API_KEY not found in env")
        return False
        
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    prompt = "Say 'Groq OK'"
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": "You are an expert agricultural scientist. Provide practical, scientist, and farmer-friendly advice."},
            {"role": "user", "content": "Say 'Groq OK'"}
        ],
        "max_tokens": 900
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        if response.status_code == 200:
            content = response.json()['choices'][0]['message']['content']
            print(f"[OK] Groq Success: {content}")
            return True
        else:
            print(f"[FAIL] Groq Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"[ERROR] Groq Error: {e}")
        return False

def test_gemini():
    print("\n--- Testing Gemini API (New SDK) ---")
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[FAIL] GEMINI_API_KEY not found in env")
        return False

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents="Say 'Gemini OK'",
        )
        print(f"[OK] Gemini Success: {response.text.strip()}")
        return True
    except Exception as e:
        print(f"[ERROR] Gemini Error: {e}")
        return False

def test_openai():
    print("\n--- Testing OpenAI API ---")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("[FAIL] OPENAI_API_KEY not found in env")
        return False

    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": "Say 'OpenAI OK'"}],
        "max_tokens": 10
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        if response.status_code == 200:
            content = response.json()['choices'][0]['message']['content']
            print(f"[OK] OpenAI Success: {content}")
            return True
        else:
            print(f"[FAIL] OpenAI Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"[ERROR] OpenAI Error: {e}")
        return False

def test_deepinfra():
    print("\n--- Testing DeepInfra API ---")
    api_key = os.getenv("DEEPINFRA_API_KEY")
    if not api_key:
        print("[FAIL] DEEPINFRA_API_KEY not found in env")
        return False

    url = "https://api.deepinfra.com/v1/openai/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "meta-llama/Meta-Llama-3-70B-Instruct",
        "messages": [{"role": "user", "content": "Say 'DeepInfra OK'"}],
        "max_tokens": 10
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        if response.status_code == 200:
            content = response.json()['choices'][0]['message']['content']
            print(f"[OK] DeepInfra Success: {content}")
            return True
        else:
            print(f"[FAIL] DeepInfra Failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"[ERROR] DeepInfra Error: {e}")
        return False

if __name__ == "__main__":
    print("Starting AI API Verification...")
    g_ok = test_groq()
    gm_ok = test_gemini()
    o_ok = test_openai()
    di_ok = test_deepinfra()
    
    print("\n--- Summary ---")
    print(f"Groq: {'[OK] Working' if g_ok else '[FAIL] Failed'}")
    print(f"Gemini: {'[OK] Working' if gm_ok else '[FAIL] Failed'}")
    print(f"OpenAI: {'[OK] Working' if o_ok else '[FAIL] Failed'}")
    print(f"DeepInfra: {'[OK] Working' if di_ok else '[FAIL] Failed'}")
