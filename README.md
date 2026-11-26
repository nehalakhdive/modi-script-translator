<div align="center">

# 📜 Modi Lipi to Marathi Translator

**Bridge centuries of Marathi heritage with modern AI — transcribe historical Modi script images and Unicode Modi text into clean, readable Devanagari Marathi.**

![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Python_3.10+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o_Vision-412991?style=for-the-badge&logo=openai&logoColor=white)

</div>

---

## ✨ Overview

**Modi Lipi Translator** is a full-stack web application built with **React (Vite)** and **FastAPI** that converts historical **Modi script** (*Modi Lipi*, Unicode block `U+11600–U+1165F`) into standard **Marathi (Devanagari)**.

Whether you are working with **photographed calligraphy / scanned manuscripts** or **raw Unicode Modi text**, the translator combines deterministic script mapping, Levenshtein dictionary matching, and **OpenAI GPT-4o** paleographic reasoning to produce accurate, readable Marathi output.

---

## 🚀 Key Features

- **🖼️ Dual Translation Modes**
  - **Modi Lipi Image Mode**: Upload `.png`, `.jpg`, or `.jpeg` images of handwritten or stylized Modi/Marathi script for end-to-end AI extraction and restoration.
  - **Modi Script Text Mode**: Paste or type Unicode Modi characters (`𑘦𑘨𑘰𑘙𑘲`) for instant transliteration and grammatical refinement.
- **🧠 Hybrid Translation Pipeline**
  - **Direct Unicode Mapping**: Deterministic character-by-character conversion from Modi (`U+11600–U+1165F`) vowels, consonants, matras, punctuation, and digits to Devanagari.
  - **Dictionary Correction**: Custom Marathi vocabulary matching with **Levenshtein edit-distance** correction to fix common OCR character swaps.
  - **GPT-4o Vision & Grammar Restoration**: Paleography-aware Vision prompting paired with AI post-processing to restore missing *matras* and natural Marathi phrasing without altering meaning.
- **⚡ Smart Image Handling**: Automatic OpenCV decoding and proportional resizing (max dimension `1024px`) for fast, cost-efficient API inference.
- **📋 One-Click Export**: View both the raw extracted/mapped text and the final corrected Marathi output, then **copy to clipboard** or **download as `.txt`**.

---

## 🏗️ How It Works

```mermaid
flowchart LR
    A["Input: Modi Image or Text"] --> B{"Mode?"}
    B -- "Image (.png / .jpg)" --> C["OpenCV Decode & Resize (max 1024px)"]
    C --> D["GPT-4o Vision Paleographic OCR"]
    D --> E["Modi -> Devanagari Mapping"]
    B -- "Unicode Text" --> E
    E --> F["Levenshtein Dictionary Correction"]
    F --> G["GPT-4o Marathi Grammar Restoration"]
    G --> H["Final Devanagari Marathi Output"]
```

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, Vite 8, Axios, Lucide React |
| **Backend** | Python 3.10+, FastAPI, Uvicorn, Pydantic |
| **AI & Vision** | OpenAI SDK (`gpt-4o` Vision & Chat Completions) |
| **Image Processing** | OpenCV (`opencv-python`), Pillow, NumPy, `pytesseract` |

---

## 📂 Project Structure

```text
final-modi/
├── backend/
│   ├── main.py              # FastAPI server, Modi-Devanagari mapper, OCR & GPT-4o pipeline
│   ├── requirements.txt     # Python dependencies
│   └── .env.example         # Environment variable template
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main React UI (Image & Text translator modes)
│   │   ├── App.css          # Component styling
│   │   ├── index.css        # Global styles
│   │   └── main.jsx         # React entry point
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── test_api.py              # Quick Python script to test the /translate endpoint
├── .gitignore
└── README.md
```

---

## ⚙️ Getting Started

### Prerequisites

- **Python** `3.10+`
- **Node.js** `18+` & **npm**
- **OpenAI API Key** with access to `gpt-4o`
- **Tesseract OCR** *(optional/configured in `backend/main.py` at `C:\Program Files\Tesseract-OCR\tesseract.exe` on Windows; update or adjust if running Tesseract on macOS/Linux)*

---

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Backend Setup (FastAPI)

Navigate to the `backend/` folder, create a virtual environment, install dependencies, and configure your `.env` file:

**macOS / Linux:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

**Windows (PowerShell):**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `backend/.env` and add your OpenAI API key:
```env
OPENAI_API_KEY=sk-your-actual-openai-api-key
```

Start the backend server:
```bash
python main.py
```
The API will be available at `http://localhost:8000` (interactive Swagger docs at `http://localhost:8000/docs`).

---

### 3. Frontend Setup (React + Vite)

Open a new terminal window, navigate to `frontend/`, install packages, and start the dev server:

```bash
cd frontend
npm install
npm run dev
```

Open the URL printed in your terminal (typically `http://localhost:5173`) in your browser.

---

## 📡 API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Health check (`{"message": "Modi Lipi Translator API is running"}`) |
| `POST` | `/translate` *(alias: `/translate-image`)* | Upload a multipart image (`file`) to extract and translate Modi/Marathi script |
| `POST` | `/translate-text` | Send JSON `{"text": "..."}` containing Modi Unicode text for transliteration & correction |

**Example Response (`200 OK`):**
```json
{
  "raw_text": "𑘦𑘨𑘰𑘙𑘲",
  "corrected_text": "मराठी",
  "marathi_text": "मराठी"
}
```

---

## 💡 Troubleshooting

- **AI Refusal Messages**: If GPT-4o Vision returns a refusal (e.g., *"I'm unable to extract text from images"*), crop out UI chrome, watermarks, or surrounding interface elements so only the manuscript/text is visible.
- **Image Clarity**: Ensure scanned or photographed text is well-lit, sharp, and high-contrast for best transcription accuracy.
- **CORS / API URL**: The frontend connects to `http://localhost:8000` by default (`API_URL` in `frontend/src/App.jsx`). Update it if you deploy the backend elsewhere.

---

<div align="center">
  <sub>Preserving Modi Lipi through intelligent transliteration ✨</sub>
</div>
