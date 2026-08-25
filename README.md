# Multi-Modal Input Layer for Agentic AI

> Enterprise-grade preprocessing framework developed during the **Jio Platforms Limited – AI SDLC Transformation Internship**.

![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python)
![Status](https://img.shields.io/badge/Status-Completed-success?style=for-the-badge)
![AI](https://img.shields.io/badge/AI-HuggingFace-orange?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

---

# 📖 Overview

The **Multi-Modal Input Layer** is a modular preprocessing framework that standardizes heterogeneous user inputs before they are processed by an AI agent.

Rather than allowing the AI model to directly process raw files, the framework validates, classifies, preprocesses, and converts every supported input into a **standardized JSON schema**, ensuring consistency, scalability, and maintainability across the pipeline.

The project demonstrates enterprise software design principles including modular architecture, intelligent routing, schema standardization, robust error handling, and seamless AI integration.

---

# ✨ Features

- Multi-modal input processing
- Intelligent input routing
- Standardized JSON schema generation
- Native PDF and DOCX text extraction
- OCR fallback for scanned documents
- Vision-language image understanding
- Text preprocessing with metadata generation
- Centralized configuration management
- Retry mechanism for API failures
- Modular and extensible architecture
- Offline unit testing
- AI Agent integration

---

# 🏗️ System Architecture

```mermaid
flowchart TB

    %% ---------- INPUT ----------
    subgraph INPUT["Input Layer"]
        U[User]
        T[📝 Text]
        I[🖼️ Image]
        D[📄 PDF / DOCX]
        O[📁 Other Files]
    end

    %% ---------- CORE ----------
    subgraph CORE["Multi-Modal Input Layer"]

        V[Input Validation]

        R[Input Router]

        TP[Text Preprocessor]

        IP[Image Preprocessor]

        DP[Document Preprocessor]

        FP[Fallback Extractor]

        SM[Schema Mapper]

        EH[Error Handling & Retry]

    end

    %% ---------- AI ----------
    subgraph AI["AI Processing"]

        JSON[Standardized JSON]

        AGENT[AI Agent]

        HF[Hugging Face Models]

    end

    %% ---------- OUTPUT ----------
    subgraph OUTPUT["Output"]

        RESPONSE[Final Response]

    end

    U --> T
    U --> I
    U --> D
    U --> O

    T --> V
    I --> V
    D --> V
    O --> V

    V --> R

    R --> TP
    R --> IP
    R --> DP
    R --> FP

    TP --> SM
    IP --> SM
    DP --> SM
    FP --> SM

    SM --> EH

    EH --> JSON

    JSON --> AGENT

    AGENT --> HF

    HF --> RESPONSE
```

---

# 🔄 Processing Workflow

```mermaid
sequenceDiagram

    participant User
    participant Router
    participant Processor
    participant Schema
    participant Agent
    participant AI

    User->>Router: Submit Input
    Router->>Processor: Detect & Route Modality
    Processor->>Schema: Extract & Normalize Content
    Schema->>Agent: Standardized JSON
    Agent->>AI: Generate Response
    AI-->>User: Final Output
```

---

# 🛠️ Technology Stack

| Category | Technologies |
|----------|--------------|
| Programming Language | Python 3 |
| AI Models | Qwen2.5-7B-Instruct, GLM-4.5V |
| APIs | Hugging Face Inference API |
| Document Processing | pdfplumber, PyPDF2, python-docx |
| OCR | pdf2image + Vision Language Model |
| Image Processing | Pillow |
| Configuration | python-dotenv |
| HTTP Client | Requests |
| Testing | PyTest |

---
## 📂 Project Structure

```text
Multi-Modal-Input-Layer/
│
├── mm_input_layer/
│   ├── preprocessors/
│   │   ├── text.py
│   │   ├── image.py
│   │   ├── document.py
│   │   └── fallback.py
│   │
│   ├── router.py
│   ├── schema.py
│   ├── hf_client.py
│   ├── config.py
│   └── agent.py
│
├── tests/
│   └── test_pipeline.py
│
├── samples/
│   ├── image.png
│   ├── sample.pdf
│   └── sample_audio.mp3
│
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── main.py
└── requirements.txt
```


# ⚙️ Installation

```bash
git clone https://github.com/Aagam124/Multi-Modal-Input-Layer-for-Enterprise-AI-Systems.git
cd Multi-Modal-Input-Layer-for-Enterprise-AI-Systems

pip install -r requirements.txt
```

Create a `.env` file:

```env
HF_API_TOKEN=your_huggingface_api_token
```

---

# ▶️ Usage

```bash
python main.py --text "Hello World"

python main.py --file image.jpg

python main.py --file sample.pdf
```

---

# 📋 Sample Output

```json
{
  "input_type": "document",
  "content": "Extracted text...",
  "source_format": ".pdf",
  "timestamp": "2026-07-27T12:00:00Z",
  "metadata": {
    "success": true,
    "extraction_method": "native"
  }
}
```

---

# 🧪 Testing

```bash
pytest

# or

python tests/test_pipeline.py
```

---

# 🚧 Future Enhancements

- Streaming support
- Video preprocessing
- Memory integration
- Retrieval-Augmented Generation (RAG)
- Cloud deployment
- Real-time monitoring dashboard

---

# 👨‍💻 Internship Information

**Organization:** Jio Platforms Limited

**Domain:** AI SDLC Transformation

**Project:** Multi-Modal Input Layer for Agentic AI

---

# 👤 Author

**Aagam Jain**

B.Tech Computer Science Engineering

Medi-Caps University

GitHub: https://github.com/Aagam124

---

# 📄 License

This project is licensed under the MIT License.

---

⭐ If you found this project useful, consider giving it a star.
