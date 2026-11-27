# 🎓 NIELIT Deemed to be University AI Assistant

<p align="center">
  <strong>Official AI Helpdesk for NIELIT Deemed to be University (Main Campus: Ropar, Punjab) — India's only Deemed University exclusively dedicated to Electronics & IT under MeitY, Govt. of India.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/PyTorch-2.5%2B%20%7C%20CUDA-ee4c2c?logo=pytorch&logoColor=white" alt="PyTorch CUDA">
  <img src="https://img.shields.io/badge/Architecture-RAG%20%2B%20Local%20SLM-blueviolet" alt="RAG Architecture">
  <img src="https://img.shields.io/badge/Streaming-SSE%20Enabled-success" alt="SSE Streaming">
  <img src="https://img.shields.io/badge/Dataset-5%2C159%20Samples-orange" alt="Dataset 5159 Samples">
  <img src="https://img.shields.io/badge/Model-Qwen2.5--0.5B--Instruct-blueviolet" alt="Qwen2.5 0.5B">
  <img src="https://img.shields.io/badge/Fine--Tuning-LoRA%20Ready-red" alt="LoRA Ready">
  <img src="https://img.shields.io/badge/Docker-Ready-2496ed?logo=docker&logoColor=white" alt="Docker Ready">
  <img src="https://img.shields.io/badge/Tests-Pytest%20Passing-brightgreen" alt="Pytest Passing">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License">
</p>

---

## 📑 Table of Contents

- [Overview](#-overview)
- [Official University Facts](#-official-university-facts)
- [Architecture: RAG vs. Fine-Tuning (Clarification)](#-architecture-rag-vs-fine-tuning-clarification)
- [How to Fine-Tune the Model (Optional)](#-how-to-fine-tune-the-model-optional)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [Project Structure](#-project-structure)
- [Quick Start Guide](#-quick-start-guide)
  - [Windows 1-Click Launch](#windows-1-click-launch)
  - [Manual Setup](#manual-setup)
  - [Docker & Docker Compose](#docker--docker-compose)
- [API Reference](#-api-reference)
- [Testing & Quality Assurance](#-testing--quality-assurance)
- [License & Acknowledgments](#-license--acknowledgments)

---

## 🌟 Overview

The **NIELIT Deemed to be University Assistant** is an offline, hardware-accelerated conversational helpdesk built to provide verified institutional guidance for candidates, parents, and researchers.

All responses are grounded in verified university records, with an integrated **out-of-domain firewall**, conversational reasoning engine, and instant token streaming.

---

## 🏛 Official University Facts

| Attribute | Official Details |
| :--- | :--- |
| **Institution** | **NIELIT Deemed to be University** (Main Campus: Ropar, Punjab) |
| **Ministry** | Ministry of Electronics and Information Technology (MeitY), Government of India |
| **Vice Chancellor (VC)** | **Dr. Madan Mohan Tripathi** |
| **Executive Director (ED)** | **Mr. Deepak Wasan** |
| **Registrar** | **Dr. Manish Arora** (Scientist 'F') |
| **Head of Training (HOD)** | **Mrs. Anita Budhiraja** (Scientist 'E') |
| **Campus Location** | Birla Farms, Bada Phull, Rupnagar (Ropar), Punjab - 140001 (Adjacent to IIT Ropar) |
| **Admission Helplines** | **98156-06485** or **01881-257008** (Mon-Fri, 9:00 AM - 5:30 PM) |
| **Official Email** | `training.chd@nielit.gov.in` |
| **Web Portals** | `nielit.ac.in` and `www.nielit.gov.in/ropar` |
| **B.Tech CSE (AI & ML)** | 4-Year, AICTE-approved, **60 Seats**, JoSAA/CSAB counseling via JEE Main (~Rs. 50,000/sem) |
| **M.Tech Specializations** | AI, Data Engineering, Cyber Forensics, IoT (CCMT/GATE & Institute Test, ~Rs. 35k-40k/sem) |
| **New Programmes** | **BCA (Honours)** in AI & Data Science (NEP 2020), **PhD**, and 3-Year CSE Polytechnic Diploma |
| **Placements** | Highest: **Rs. 18 LPA** (Cyber Security) \| Average: **Rs. 4.5 LPA** (Intel, Dell, Wipro, Infosys, TCS) |
| **Hostel & Living** | Hostel Rent: **Rs. 1,600/month** \| Mess: **Rs. 4,000 - 4,500/month** |

---

## 🧠 Architecture: RAG vs. Fine-Tuning (Clarification)

### Is the model currently fine-tuned?
**No, the model's neural network weights have not been altered.** The application currently runs on **RAG (Retrieval-Augmented Generation)** using the base pre-trained `Qwen2.5-0.5B-Instruct` model.

### Understanding the Difference:

| Feature | Current RAG Approach | Fine-Tuning (Weight Training) |
| :--- | :--- | :--- |
| **How It Works** | Dynamically retrieves verified facts from [`knowledge.json`](knowledge.json) and injects them into the prompt at runtime. | Alters the neural network weights across layers using gradient descent on [`dataset.jsonl`](dataset.jsonl). |
| **Model Weights** | Original `Qwen2.5-0.5B-Instruct` base weights. | Creates custom adapter weights (LoRA checkpoints). |
| **Updating Facts** | **Instant**: Update fees, dates, or helplines in `knowledge.json` in 5 seconds without retraining. | **Slow**: Requires re-running the training loop every time facts change. |
| **Hallucination Risk** | **Extremely Low**: Bounded strictly to verified context with explicit fallback phone numbers. | **Moderate**: Can occasionally hallucinate dates, fees, or phone numbers if not constrained by context. |
| **Training Cost** | **Zero training required**: Runs immediately out of the box. | Requires 15–20 minutes of GPU training time. |

---

## 🛠 How to Fine-Tune the Model (Optional)

If you would like the model to permanently internalize the university's persona, refusal firewall, and knowledge into its neural weights without relying on retrieved context:

### 1. The Dataset
The project includes [`generate_dataset.py`](generate_dataset.py), which produces **[`dataset.jsonl`](dataset.jsonl)** (5,159 deduplicated, weighted instruction samples in Alpaca/ChatML format):
- Natural language variations across leadership, admissions, fees, and placements.
- Chain-of-Thought (CoT) eligibility reasoning (General $\ge$ 50%, SC/ST $\ge$ 45%).
- Out-of-domain firewall refusal training pairs.

### 2. Install Fine-Tuning Dependencies
```bash
pip install peft datasets
```

### 3. Run the LoRA Training Script
Execute the included LoRA training script:
```bash
python train_lora.py
```
- **Method**: Parameter-Efficient Fine-Tuning (PEFT) using LoRA (rank $r=8$, alpha $\alpha=16$).
- **Target Modules**: `q_proj`, `v_proj`, `k_proj`, `o_proj`.
- **Hardware**: Takes ~15 minutes on an NVIDIA GeForce RTX 2050 (4 GB VRAM).
- **Output**: Saves adapted LoRA weights to `./lora_adapter/`.

---

## ✨ Key Features

- **⚡ Real-Time SSE Token Streaming**: Words appear immediately as they are generated using Server-Sent Events (`/chat/stream`).
- **🛡️ Out-of-Domain Firewall**: Off-topic queries (recipes, general trivia, code generation) are filtered with a polite refusal bounding the scope to NIELIT University.
- **🔒 100% Offline & Private**: Zero external API dependencies (OpenAI/Gemini). Runs entirely locally on your hardware.
- **🚀 GPU Hardware Acceleration**: Automatically runs in `float16` on NVIDIA CUDA GPUs (e.g. RTX 2050 / 30xx / 40xx) with CPU fallback.
- **🎯 Precision RAG Engine**: Word-boundary matching (`\bkeyword\b`), title weighting, and multi-turn context augmentation.
- **🎨 Modern Web Interface**:
  - Dark / Light Mode with `localStorage` persistence.
  - Text-to-Speech (TTS) "Listen" button for accessibility.
  - Export full chat transcript to Markdown (`.md`).
  - Auto-resizing multi-line textarea (`Enter` to submit, `Shift + Enter` for newline).
  - Stop generating / abort stream button.

---

## 📁 Project Structure

```
chatbot/
│
├── app.py                  # Core backend: Flask, RAG engine, firewall, SSE streaming & SLM inference
├── knowledge.json          # Factual repository: 13 official NIELIT Deemed University topics
├── generate_dataset.py     # Dataset generator script (5,159 instruction pairs)
├── dataset.jsonl           # Generated instruction dataset ready for fine-tuning
├── train_lora.py           # Standalone LoRA fine-tuning training script (PEFT)
├── requirements.txt        # Pinned Python package dependencies
├── run.bat                 # 1-Click Windows execution launcher
├── Dockerfile              # Production container build
├── docker-compose.yml      # Multi-container orchestration with NVIDIA GPU reservation
├── .gitignore              # Ignores venv, pycache, checkpoints, and logs
│
├── templates/
│   └── index.html          # Polished UI: SSE streaming, dark mode, TTS, Markdown & auto-resize
│
├── tests/
│   └── test_assistant.py   # Automated pytest suite for retrieval, firewall & streaming
│
└── README.md               # Complete documentation
```

---

## 🚀 Quick Start Guide

### Windows 1-Click Launch
1. Double-click **`run.bat`**.
2. Open your browser and navigate to:
   ```
   http://localhost:5000
   ```

---

### Manual Setup

```bash
# 1. Clone repository
git clone https://github.com/your-repo/nielit-university-chatbot.git
cd nielit-university-chatbot

# 2. Create virtual environment
python -m venv venv
.\venv\Scripts\activate   # Linux/macOS: source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the application
python app.py
```

---

### Docker Deployment

```bash
docker compose up --build
```
The server will be available at `http://localhost:5000`.

---

## 📡 API Reference

### 1. `POST /chat/stream` (SSE Streaming)
```json
{
  "message": "Who is the Vice Chancellor of NIELIT Deemed to be University?",
  "history": []
}
```
**Stream Response**:
```
data: {"token": "", "sources": ["University Administration & Leadership"]}
data: {"token": "The ", "sources": []}
data: {"token": "Vice Chancellor ", "sources": []}
data: {"token": "(VC) is Dr. Madan Mohan Tripathi.", "sources": []}
data: [DONE]
```

---

### 2. `POST /chat` (Synchronous)
Returns complete reply and cited sources in JSON format.

---

### 3. `GET /api/status`
Returns server operational health, active GPU, and loaded knowledge records.

---

## 🧪 Testing & Quality Assurance

Run the automated test suite with `pytest`:
```bash
python -m pytest tests/test_assistant.py -v
```

All 6 test cases pass:
- `test_knowledge_base_integrity`: Validates schema & university identity.
- `test_firewall_and_fast_responses`: Validates greetings & off-topic firewall refusals.
- `test_retrieval_accuracy_leadership_and_btech`: Validates VC, Registrar, B.Tech intake & fee retrieval.
- `test_status_endpoint`: Telemetry health reporting.
- `test_chat_sync_endpoint`: Synchronous generation test.
- `test_chat_stream_endpoint`: Server-Sent Events (SSE) format test.

---

## 📜 License & Acknowledgments

- **License**: Released under the [MIT License](https://opensource.org/licenses/MIT).
- **Institution**: Developed for **NIELIT Deemed to be University** (Main Campus: Ropar), under the Ministry of Electronics and Information Technology (MeitY), Government of India.
- **Model**: Powered by [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct).
