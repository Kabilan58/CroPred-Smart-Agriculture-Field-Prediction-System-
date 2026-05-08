# CroPred: Intelligence-First Agriculture Platform

**CroPred** is a professional, recruitment-ready Machine Learning platform designed to empower farmers with data-driven insights. It combines industrial-grade ML models with a modern AI Advisory layer to provide precise crop recommendations, fertilizer suggestions, and disease detection.

## 🚀 Key Features
- **Crop Recommendation**: Predictive analysis based on soil NPK, temperature, and humidity.
- **Disease Detection**: High-accuracy leaf analysis using ResNet9 deep learning architecture.
- **Fertilizer Suggestion**: Optimized nutrient calculations for maximizing yield.
- **Smart Weather Advisory**: Real-time forecast integration with agricultural risk assessment.
- **AI Intelligence Layer**: Bilingual (English/Tamil) advisory that simplifies ML results for end-users.
- **Open Ideas**: A community-driven forum for sharing agricultural innovations.

## 🛠️ Tech Stack
- **Languages**: Python 3.11+
- **Frameworks**: Flask, PyTorch, Scikit-learn
- **Data Science**: Pandas, NumPy, Matplotlib
- **AI/LLM**: GPT-4o-mini (via OpenAI)
- **Deployment**: Render (Production Ready)
- **Database**: SQLite (Development) / PostgreSQL (Production)

## 📦 Project Structure
The project is architected with a focus on modularity and security:
- `app.py`: Centralized logic and routing.
- `models/`: High-performance serialized ML weights.
- `utils/`: Core processing units for ML and AI modules.
- `weather/`: Meteorological logic and advisory engine.
- `simplified/`: A **Lite (Showcase)** version with authentication removed for direct public access.

## ⚡ Quick Start
1. **Clone & Install**:
   ```bash
   git clone https://github.com/your-username/CroPred.git
   pip install -r requirements.txt
   ```
2. **Environment Setup**:
   Create a `.env` file and add your `SECRET_KEY`, `WEATHER_API_KEY`, and `OPENAI_API_KEY`.
3. **Run**:
   ```bash
   python app.py
   ```
4. Download --Fontawesome package and world.geojson package
  
This project demonstrates expertise in:
- Full-stack AI/ML integration.
- Secure environment management.
- Scalable Flask architecture.
- Modern UI/UX design.

---
*Created for the Public ML Showcase.*
