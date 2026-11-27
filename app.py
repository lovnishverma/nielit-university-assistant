"""NIELIT Deemed to be University (Ropar) - Official AI Helpdesk Backend."""
import json
import logging
import os
import re
import threading
from pathlib import Path
from typing import Any, Dict, Generator, List, Tuple

import torch
from flask import Flask, Response, jsonify, render_template, request
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

# ---------------------------------------------------------
# Configuration & Logging
# ---------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("NIELIT_University_Chatbot")

BASE_DIR = Path(__file__).resolve().parent
KB_PATH = BASE_DIR / "knowledge.json"
LOCAL_MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
MAX_HISTORY_TURNS = 4
MAX_NEW_TOKENS = 320
TOP_K_RETRIEVAL = 3

# ---------------------------------------------------------
# Hardware & Model Initialization
# ---------------------------------------------------------
device = "cuda" if torch.cuda.is_available() else "cpu"
device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"
logger.info(f"Target compute device: {device} ({device_name})")

try:
    logger.info(f"Loading tokenizer: {LOCAL_MODEL_ID}...")
    tokenizer = AutoTokenizer.from_pretrained(LOCAL_MODEL_ID)

    # Memory optimization: float16 on GPU, bfloat16 on CPU if supported
    if device == "cuda":
        dtype = torch.float16
    elif hasattr(torch, "bfloat16"):
        dtype = torch.bfloat16
    else:
        dtype = torch.float32
    logger.info(f"Loading model ({dtype}): {LOCAL_MODEL_ID}...")
    local_model = AutoModelForCausalLM.from_pretrained(
        LOCAL_MODEL_ID,
        torch_dtype=dtype,
        device_map=device
    )
    local_model.eval()
    logger.info("Local SLM loaded and ready for inference.")
except Exception as e:
    logger.exception(f"Failed to load model {LOCAL_MODEL_ID}: {e}")
    raise SystemExit(e)

# Lock for single-flight generation to protect VRAM allocations
gen_lock = threading.Lock()

# ---------------------------------------------------------
# Knowledge Base & Retrieval Engine
# ---------------------------------------------------------
def load_kb() -> List[Dict[str, Any]]:
    if not KB_PATH.exists():
        logger.error(f"Knowledge base file not found at {KB_PATH}")
        return []
    with open(KB_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    logger.info(f"Loaded {len(data)} entries from knowledge base.")
    return data

KB = load_kb()

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "of", "in", "at", "to", "for", "with", "on", "by", "from", "and", "or",
    "what", "how", "when", "where", "who", "which", "why", "do", "does", "did",
    "can", "could", "would", "should", "i", "me", "my", "we", "us", "our",
    "you", "your", "they", "them", "their", "it", "its", "about", "tell",
    "please", "give", "know", "information", "details"
}

def tokenize(text: str) -> List[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOPWORDS]

def retrieve(query: str, history: List[Dict[str, str]] = None, k: int = TOP_K_RETRIEVAL) -> List[Dict[str, Any]]:
    clean_query = query.strip().lower()

    # Query augmentation for short follow-ups
    augmented_query = clean_query
    if len(tokenize(clean_query)) <= 3 and history:
        for turn in reversed(history):
            if turn.get("role") == "user" and turn.get("content"):
                prev_text = turn["content"].strip().lower()
                augmented_query = f"{prev_text} {clean_query}"
                break

    q_tokens = set(tokenize(augmented_query))
    scored: List[Tuple[float, Dict[str, Any]]] = []

    for entry in KB:
        score = 0.0

        for kw in entry.get("keywords", []):
            kw_clean = kw.lower()
            if " " in kw_clean:
                if kw_clean in clean_query:
                    score += 5.5
                elif kw_clean in augmented_query:
                    score += 3.0
            else:
                pattern = r"\b" + re.escape(kw_clean) + r"\b"
                if re.search(pattern, clean_query):
                    score += 4.0
                elif re.search(pattern, augmented_query):
                    score += 2.0

        title_tokens = set(tokenize(entry.get("title", "")))
        title_overlap = len(q_tokens & title_tokens)
        score += title_overlap * 2.0

        body_tokens = set(tokenize(entry.get("text", "")))
        content_overlap = len(q_tokens & body_tokens)
        score += content_overlap * 0.5

        if score > 0.0:
            scored.append((score, entry))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored[:k]]

# ---------------------------------------------------------
# Conversational Fast Path & Firewall (Refusal Engine)
# ---------------------------------------------------------
GREETING_REGEX = re.compile(r"^(hi|hello|hey|good morning|good afternoon|good evening|namaste|greetings)(\s+bot|\s+there)?[\s\!.,?]*$", re.IGNORECASE)
THANKS_REGEX = re.compile(r"^(thank you|thanks|thanks a lot|okay thanks|thx|great thanks)[\s\!.,?]*$", re.IGNORECASE)
WHO_REGEX = re.compile(r"^(who are you|what is this bot|university name|what can you do)[\s\!.,?]*$", re.IGNORECASE)

OFF_TOPIC_QUERIES = {
    "who is the pm", "how to make pasta", "capital of france", "write python sort code",
    "tell me a joke", "weather forecast", "who won the cricket match", "solve 2+2",
    "meaning of life", "who is the president", "recipe", "python code"
}
FIREWALL_REFUSAL = (
    "I am the NIELIT Deemed University Assistant. I can ONLY answer questions related to "
    "Admissions, Courses (B.Tech/M.Tech/BCA/PhD), Fees, Faculty, and Campus Facilities at "
    "NIELIT Deemed to be University, Ropar."
)

def check_fast_response(msg: str) -> str:
    cleaned = msg.strip().lower()
    clean_no_punct = re.sub(r"[^\w\s]", "", cleaned).strip()

    # Exact off-topic firewall match
    if clean_no_punct in OFF_TOPIC_QUERIES:
        return FIREWALL_REFUSAL

    if GREETING_REGEX.match(cleaned):
        return (
            "Hello! I am the official AI Assistant for **NIELIT Deemed to be University** (Main Campus: Ropar).\n\n"
            "We are India's only Deemed University exclusively dedicated to Electronics & IT under MeitY, Govt. of India. "
            "I can assist you with:\n"
            "• **B.Tech CSE (AI & ML)**: Admissions (JoSAA/CSAB), 60 seats, eligibility & fees\n"
            "• **M.Tech Programmes**: AI, Data Eng, Cyber Forensics, IoT (CCMT/GATE & Institute Test)\n"
            "• **New Programmes**: BCA (Honours) in AI & Data Science, PhD, and Polytechnic Diplomas\n"
            "• **Campus & Life**: Hostel rent, mess fees, GPU labs, and faculty leadership\n\n"
            "How can I help you today?"
        )
    if THANKS_REGEX.match(cleaned):
        return "You're welcome! Feel free to ask more about NIELIT Deemed to be University admissions, fees, or courses."
    if WHO_REGEX.match(cleaned):
        return (
            "I am the official AI Assistant for **NIELIT Deemed to be University** (Main Campus: Ropar). "
            "We are India's only Deemed University exclusively dedicated to Electronics & IT under MeitY, Govt. of India."
        )
    return ""

# ---------------------------------------------------------
# Prompt Engineering & Generation
# ---------------------------------------------------------
SYSTEM_PROMPT = (
    "You are the official AI Assistant for NIELIT Deemed to be University (Main Campus: Ropar), "
    "an autonomous institution under the Ministry of Electronics and Information Technology (MeitY), Government of India.\n"
    "Guidelines:\n"
    "1. Answer strictly using the provided Verified Context.\n"
    "2. If asked about university leadership, note that Vice Chancellor is Dr. Madan Mohan Tripathi, "
    "Executive Director is Mr. Deepak Wasan, Registrar is Dr. Manish Arora, and Head of Training is Mrs. Anita Budhiraja.\n"
    "3. For B.Tech eligibility: 10+2 with Physics & Math, min 50% for General (45% for SC/ST), with JEE Main score.\n"
    "4. If a question is completely unrelated to NIELIT Deemed University admissions, faculty, fees, courses, or campus life, "
    "politely refuse using: 'I am the NIELIT Deemed University Assistant. I can ONLY answer questions related to "
    "Admissions, Courses (B.Tech/M.Tech/BCA), Fees, Faculty, and Campus Facilities.'\n"
    "5. Admission Helpline: 98156-06485 or 01881-257008 | Email: training.chd@nielit.gov.in | Portal: nielit.ac.in."
)

def build_messages(history: List[Dict[str, str]], user_msg: str) -> Tuple[List[Dict[str, str]], List[str]]:
    docs = retrieve(user_msg, history=history)
    referenced_titles = [d.get("title", "Reference") for d in docs]

    if docs:
        context_str = "\n\n".join(f"### {d['title']}\n{d['text']}" for d in docs)
    else:
        context_str = "No specific reference documents found for this query in the university repository."

    system_content = f"{SYSTEM_PROMPT}\n\n=== VERIFIED CONTEXT ===\n{context_str}"
    messages = [{"role": "system", "content": system_content}]

    for turn in history[-MAX_HISTORY_TURNS * 2:]:
        role = turn.get("role")
        content = turn.get("content")
        if role in ("user", "assistant") and isinstance(content, str):
            messages.append({"role": role, "content": content[:1200]})

    messages.append({"role": "user", "content": user_msg})
    return messages, referenced_titles

def generate_reply(messages: List[Dict[str, str]]) -> str:
    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )
    inputs = tokenizer(prompt, return_tensors="pt").to(device)

    with gen_lock, torch.no_grad():
        output = local_model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=True,
            temperature=0.2,
            top_p=0.9,
            repetition_penalty=1.1,
            pad_token_id=tokenizer.eos_token_id,
        )

    new_tokens = output[0][inputs["input_ids"].shape[1]:]
    reply = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
    return reply

# ---------------------------------------------------------
# Flask Web Server & Endpoints
# ---------------------------------------------------------
app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/status", methods=["GET"])
def status():
    """Telemetry diagnostic endpoint."""
    return jsonify({
        "status": "online",
        "university": "NIELIT Deemed to be University (Main Campus: Ropar)",
        "model": LOCAL_MODEL_ID,
        "device": device,
        "device_name": device_name,
        "knowledge_entries": len(KB)
    })

@app.route("/chat", methods=["POST"])
def chat():
    """Synchronous chat endpoint."""
    data = request.get_json(silent=True) or {}
    user_msg = (data.get("message") or "").strip()
    history = data.get("history") or []

    if not user_msg:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(user_msg) > 600:
        return jsonify({"error": "Message exceeds maximum length of 600 characters."}), 400

    fast_reply = check_fast_response(user_msg)
    if fast_reply:
        return jsonify({"reply": fast_reply, "sources": []})

    try:
        messages, referenced_titles = build_messages(history, user_msg)
        reply = generate_reply(messages)
        if not reply:
            reply = (
                "For detailed assistance on this query, please contact the NIELIT Deemed University Admission Helpline "
                "at 98156-06485 / 01881-257008 or email training.chd@nielit.gov.in."
            )
        return jsonify({
            "reply": reply,
            "sources": referenced_titles
        })
    except Exception as exc:
        logger.exception("Inference failed during chat request")
        return jsonify({"error": f"Internal inference error: {str(exc)}"}), 500

@app.route("/chat/stream", methods=["POST"])
def chat_stream():
    """SSE streaming endpoint for real-time token delivery."""
    data = request.get_json(silent=True) or {}
    user_msg = (data.get("message") or "").strip()
    history = data.get("history") or []

    if not user_msg:
        return jsonify({"error": "Message cannot be empty."}), 400
    if len(user_msg) > 600:
        return jsonify({"error": "Message exceeds maximum length of 600 characters."}), 400

    fast_reply = check_fast_response(user_msg)
    if fast_reply:
        def stream_fast() -> Generator[str, None, None]:
            yield f"data: {json.dumps({'token': fast_reply, 'sources': []})}\n\n"
            yield "data: [DONE]\n\n"
        return Response(stream_fast(), mimetype="text/event-stream")

    messages, referenced_titles = build_messages(history, user_msg)

    def stream_tokens() -> Generator[str, None, None]:
        yield f"data: {json.dumps({'token': '', 'sources': referenced_titles})}\n\n"

        with gen_lock:
            prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            inputs = tokenizer(prompt, return_tensors="pt").to(device)
            streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)

            gen_kwargs = dict(
                **inputs,
                streamer=streamer,
                max_new_tokens=MAX_NEW_TOKENS,
                do_sample=True,
                temperature=0.2,
                top_p=0.9,
                repetition_penalty=1.1,
                pad_token_id=tokenizer.eos_token_id,
            )
            thread = threading.Thread(target=local_model.generate, kwargs=gen_kwargs)
            thread.start()

            for token in streamer:
                yield f"data: {json.dumps({'token': token, 'sources': []})}\n\n"
            thread.join()

        yield "data: [DONE]\n\n"

    return Response(stream_tokens(), mimetype="text/event-stream")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    logger.info(f"Starting NIELIT Deemed University Assistant server on http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)
