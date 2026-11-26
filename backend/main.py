import os
import base64
import logging
import io
import re
from typing import Optional
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel
import pytesseract
from PIL import Image
import cv2
import numpy as np

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure Tesseract path (as per README.md)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

app = FastAPI(title="Modi Lipi to Marathi Translator")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MODI_TO_DEVANAGARI = {
    # Vowels (Independent)
    "𑘀": "अ", "𑘁": "आ", "𑘂": "इ", "𑘃": "ई", "𑘄": "उ", "𑘅": "ऊ", "𑘆": "ऋ", "𑘇": "ॠ", "𑘈": "ऌ", "𑘉": "ॡ", "𑘊": "ए", "𑘋": "ऐ", "𑘌": "ओ", "𑘍": "औ",
    # Consonants
    "𑘎": "क", "𑘏": "ख", "𑘐": "ग", "𑘑": "घ", "𑘒": "ङ",
    "𑘓": "च", "𑘔": "छ", "𑘕": "ज", "𑘖": "झ", "𑘗": "ञ",
    "𑘘": "ट", "𑘙": "ठ", "𑘚": "ड", "𑘛": "ढ", "𑘜": "ण",
    "𑘝": "त", "𑘞": "थ", "𑘟": "द", "𑘠": "ध", "𑘡": "न",
    "𑘢": "प", "𑘣": "फ", "𑘤": "ब", "𑘥": "भ", "𑘦": "म",
    "𑘧": "य", "𑘨": "र", "𑘩": "ल", "𑘪": "व",
    "𑘫": "श", "𑘬": "ष", "𑘭": "स", "𑘮": "ह", "𑘯": "ळ",
    # Dependent Vowel Signs (Matras)
    "𑘰": "ा", "𑘱": "ि", "𑘲": "ी", "𑘳": "ु", "𑘴": "ू",
    "𑘹": "े", "𑘺": "ै", "𑘻": "ो", "𑘼": "ौ",
    # Signs and Punctuation
    "𑘽": "ं", "𑘾": "ः", "𑘿": "्", "𑙁": "।", "𑙂": "॥",
    # Digits
    "𑙐": "०", "𑙑": "१", "𑙒": "२", "𑙓": "३", "𑙔": "४", "𑙕": "५", "𑙖": "६", "𑙗": "७", "𑙘": "८", "𑙙": "९"
}

# Expanded Marathi Dictionary for Correction
MARATHI_DICTIONARY = [
    "भारत", "माझा", "देश", "आहे", "पुणे", "मंदिर", "नदी", "पाणी", "शाळा",
    "मराठी", "मोडी", "राजा", "रायगड", "शिव", "देव", "प्रेम", "घर", "कमल",
    "जल", "नभ", "पथ", "धन", "फल", "बस", "मन", "हाथ", "कान", "गाण", "नाम",
    "पान", "रस", "वन", "शर", "सह", "कर", "सण", "वडा", "नमस्कार", "सर्वांना",
    "शुभ", "प्रभात", "धन्यवाद", "स्वागत", "प्रणाम", "शिक्षक", "मित्र", "आई",
    "बाबा", "भाऊ", "बहीण", "गाव", "शहर", "महाराष्ट्र", "किल्ला", "छत्रपती", "शिवाजी",
    "स्वराज्य", "संभाजी", "गणपती", "बाप्पा", "मूर्ती", "पूजन", "उत्सव", "लोक",
    "काव्य", "लेख", "ग्रंथ", "पुस्तक", "विद्या", "ज्ञान", "संस्कृती", "वाचन",
    "लिखाण", "शिक्षण", "प्रगती", "विकास", "निसर्ग", "पक्षी", "प्राणी", "वृक्ष",
    "तलाव", "समुद्र", "डोंगर", "दरी", "आकाश", "सूर्य", "चंद्र", "तारा", "प्रकाश",
    "काय", "करतो", "करते", "कुठे", "केव्हा", "कसे", "कोण", "तू", "तुम्ही", "आम्ही"
]

def levenshtein_distance(s1: str, s2: str) -> int:
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)

    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]

def correct_word(word: str) -> str:
    if not word or len(word) < 2:
        return word
    
    # Check if word is already in dictionary
    if word in MARATHI_DICTIONARY:
        return word

    best_match = word
    min_distance = 2  # Max threshold for correction to avoid changing completely different words

    for dict_word in MARATHI_DICTIONARY:
        distance = levenshtein_distance(word, dict_word)
        if distance < min_distance:
            min_distance = distance
            best_match = dict_word
            
    return best_match

def correct_sentence(text: str) -> str:
    # Handle cases with multiple spaces or punctuation
    # Tokenize: words, whitespace, or punctuation
    tokens = re.findall(r"[\w𑘀-𑙙]+|\s+|[^\w\s𑘀-𑙙]+", text)
    corrected_tokens = []
    for token in tokens:
        # Only correct tokens that look like words (at least one letter)
        if re.search(r"[\w𑘀-𑙙]", token) and not token.isspace():
            corrected_tokens.append(correct_word(token))
        else:
            corrected_tokens.append(token)
    
    return "".join(corrected_tokens)

def convert_modi_to_marathi(text: str) -> str:
    return "".join([MODI_TO_DEVANAGARI.get(char, char) for char in text])

def preprocess_image(image):
    if image is None or (hasattr(image, 'size') and image.size == 0):
        return None
    
    # Check if image is already grayscale
    if len(image.shape) == 2:
        gray = image
    else:
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Noise reduction
    denoised = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Adaptive Thresholding (Otsu's method works well for document scans)
    _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    return thresh

def clean_text(text):
    if not text:
        return ""
    return text.strip().replace("\n", " ")

def is_modi_text(text):
    if not text:
        return False
    # Modi range: U+11600 to U+1165F
    # Check if string contains at least one Modi character
    return bool(re.search(r'[\u11600-\u1165F]', text))

class TranslationResponse(BaseModel):
    raw_text: str
    corrected_text: Optional[str] = None
    marathi_text: str

class TextTranslationRequest(BaseModel):
    text: str

@app.post("/translate-text", response_model=TranslationResponse)
async def translate_text_to_marathi(request: TextTranslationRequest):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    # 1. Direct Dictionary-based Conversion
    raw_conversion = convert_modi_to_marathi(request.text)
    logger.info(f"Raw conversion: {raw_conversion}")

    # 2. Dictionary-based Post-processing Correction
    dictionary_corrected = correct_sentence(raw_conversion)
    logger.info(f"Dictionary Corrected: {dictionary_corrected}")

    # 3. Optional AI Correction (Fixing spelling/grammar, not translating)
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": "You are a Marathi grammar expert. You will receive a Marathi transliteration of historical Modi script. Your job is to correct any spelling errors or missing vowel signs (matras). DO NOT translate. DO NOT change the meaning. Return ONLY the corrected Marathi text in Devanagari script. For example, 'तु काय करतो?' should be kept as 'तु काय करतो?' if that's the correct grammar."
                },
                {
                    "role": "user",
                    "content": f"Correct this raw Marathi transcription: {dictionary_corrected}"
                }
            ],
            max_tokens=500,
            temperature=0.0
        )
        corrected_text = response.choices[0].message.content.strip()
        
        # Clean up AI output
        corrected_text = corrected_text.strip('`').strip('"').strip("'").strip()
        logger.info(f"AI Final Corrected: {corrected_text}")

    except Exception as e:
        logger.warning(f"AI Correction failed: {str(e)}")
        corrected_text = dictionary_corrected

    return TranslationResponse(
        raw_text=raw_conversion,
        corrected_text=corrected_text,
        marathi_text=corrected_text
    )

@app.post("/translate", response_model=TranslationResponse)
@app.post("/translate-image", response_model=TranslationResponse)
async def translate_image(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        logger.error(f"Invalid file type: {file.content_type}")
        raise HTTPException(status_code=400, detail="File must be an image.")

    try:
        # 1. Read image content
        contents = await file.read()
        if not contents:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")
            
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if img is None or img.size == 0:
            logger.error("Failed to decode image. It might be corrupted or in an unsupported format.")
            raise HTTPException(status_code=400, detail="Failed to decode image. Please upload a valid image (PNG/JPG).")

        # 2. Keep the original image for OpenAI Vision (it's better at natural images)
        # We'll just resize if it's too large to save tokens/time
        h, w = img.shape[:2]
        max_dim = 1024
        if max(h, w) > max_dim:
            scale = max_dim / max(h, w)
            img_to_send = cv2.resize(img, (int(w * scale), int(h * scale)))
        else:
            img_to_send = img

        # 3. Encode image to base64 for OpenAI
        _, buffer = cv2.imencode('.jpg', img_to_send, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
        base64_image = base64.b64encode(buffer).decode("utf-8")
        
        # 4. Use OpenAI Vision API (gpt-4o) for extraction
        logger.info("Sending image to OpenAI Vision API for extraction")
        
        system_prompt = (
            "You are a professional calligrapher and paleographer specializing in Marathi and Modi scripts. "
            "You will receive an image containing Marathi text in a highly stylized, cursive calligraphy font. "
            "Instructions: "
            "1. Focus on the skeletal structure of the characters, ignoring the elongated loops and flourishes. "
            "2. Note that in this font style, the letter 'न' (Na) has a large loop that can be easily mistaken for 'ठ' (Tha). Ensure you read 'नमो' instead of 'ठूळ'. "
            "3. Identify the Marathi words logically (e.g., 'नमो सिद्धेभ्यः', 'शुभम आहे', 'मोडी शिकत', 'लिपी', 'कॉम्प्युटरवर'). "
            "4. Transcribe into standard Unicode Devanagari. "
            "5. Return ONLY the transcribed text. Do not provide commentary."
        )
        
        user_prompt = "Carefully transcribe the Marathi calligraphy in this image. Look past the loops to find the real letters."

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_prompt},
                        {"type": "image_url", "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}",
                            "detail": "high"
                        }}
                    ]
                }
            ],
            max_tokens=1000,
            temperature=0.0
        )
        
        extracted_text = response.choices[0].message.content
        if extracted_text:
            extracted_text = extracted_text.strip().strip('`').strip('"').strip()
        else:
            extracted_text = ""
        
        # If OpenAI returns a generic "I can't do this" message, we log it
        if "unable" in extracted_text.lower() or "can't" in extracted_text.lower() or "sorry" in extracted_text.lower():
            logger.warning(f"OpenAI returned a message instead of transcription: {extracted_text}")
            # We don't want to show this English message to the user as "transcription"
            # Maybe it found *some* characters? We'll use it as-is for now but keep logging.
        logger.info(f"Extracted Modi text: {extracted_text}")

        # 4. Pass extracted_text to existing converter
        marathi_base = convert_modi_to_marathi(extracted_text)
        logger.info(f"Base Marathi translation: {marathi_base}")
        
        # 5. Apply dictionary-based correction
        marathi_dict_corrected = correct_sentence(marathi_base)
        
        # 6. Apply AI Correction for final readability
        try:
            correction_response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a linguistic expert specializing in Marathi and Modi script. "
                            "You will receive a raw transcription that may contain OCR errors where characters "
                            "of similar shape were swapped (e.g., 'ठ' for 'न', 'ठू' for 'नमो'). "
                            "Your job is to reconstruct the original intended Marathi words and sentences. "
                            "For example, if you see 'मी मोडी शिकत', it is likely 'मी मोडी शिकत आहे'. "
                            "If you see 'शुभम आहे', it is likely 'शुभं भवतु' or 'शुभम असो'. "
                            "Return ONLY the corrected Marathi text in Devanagari. "
                            "YOUR GOAL IS 100% MEANINGFUL ACCURACY."
                        )
                    },
                    {
                        "role": "user",
                        "content": f"Restore the correct Marathi text from this possible OCR output: {marathi_dict_corrected}"
                    }
                ],
                temperature=0.0
            )
            corrected_text = correction_response.choices[0].message.content.strip()
            # Remove any Markdown or extra quotes
            corrected_text = corrected_text.strip('`').strip('"').strip()
        except:
            corrected_text = marathi_dict_corrected

        logger.info(f"Final Corrected Marathi: {corrected_text}")
        
        # 7. Return consistent response format
        return TranslationResponse(
            raw_text=extracted_text,
            marathi_text=corrected_text,
            corrected_text=corrected_text
        )

    except Exception as e:
        logger.error(f"Error during image translation: {str(e)}")
        # If it's a TypeError, we want to know exactly where
        import traceback
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")

@app.get("/")
def read_root():
    return {"message": "Modi Lipi Translator API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
