# DeepReason — Multi-Page PDF Reasoner

An AI-assisted PDF question-answering application. Upload a PDF, enter one or more questions, and receive answers with the document sections used to generate them.

## Features
- PDF text extraction with pdfplumber
- Heuristic document sectioning with fallback chunking
- Relevant-section selection and answer generation using NVIDIA's OpenAI-compatible API
- Flask web interface for multiple questions
- Command-line interface

## Requirements
- Python 3.8+
- NVIDIA API key

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
``

Create a `.env` file in the project root:
```env
NVIDIA_API_KEY=your_nvidia_api_key
``

## Run
```bash
python app.py
``
Open http://127.0.0.1:5000.

For CLI mode, set the PDF path in `main.py` and run `python main.py`.

## Project structure
- `app.py` — Flask upload and multi-question workflow
- `parser.py` — PDF text extraction and text-file storage
- `tree.py` — document section detection and chunking
- `reasoner.py` — relevant-section selection and answer generation
- `main.py` — command-line interface
- `templates/` — upload and results pages

## Attribution
Based on the project shared at https://github.com/PorandlaThrishank/Multi-Page-Reasoner. The upstream repository did not contain a license file when reviewed. This repository preserves attribution; no additional license rights are implied. Check with the original author before redistributing or reusing the upstream code.

## Notes
- Do not commit your `.env` file or API key.
- Uploaded PDFs and extracted text may contain sensitive information; use documents you are authorized to process.
- This repository excludes generated Python bytecode and sample financial PDFs from the uploaded archive.
