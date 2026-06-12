# ForensiX V2 – AI-Powered Digital Crime Investigation Assistant

A Python + Streamlit project focused mainly on screenshot-based evidence analysis.

## Key features
- Screenshot/Image OCR using Tesseract
- OCR preprocessing for better screenshot reading
- PDF/TXT/CSV support
- Phone, email, money, URL, date, location, and person extraction
- AI-assisted entity cleanup using Ollama
- Crime classification: Extortion, Phishing, Financial Fraud, Harassment
- Risk score and warning notes
- Timeline generation from dates and chat-style times
- AI Investigator tab
- Network graph
- PDF report export

## Run
```powershell
cd ForensiX_Digital_Crime_Investigation_Assistant
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app/main.py
```

## Tesseract
Default path used by the code:
```text
C:\Program Files\Tesseract-OCR\tesseract.exe
```

## Ollama
Start Ollama and pull one model:
```powershell
ollama pull qwen2.5:3b
```
The app also tries `qwen2.5-coder:7b`, `llama3.2:3b`, and `llama3.1:8b` if available.
