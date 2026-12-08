# DocuMind AI

An intelligent document search and summarization application
powered by Retrieval-Augmented Generation (RAG).

## Overview

DocuMind AI allows users to upload PDF documents, ask
natural language questions, retrieve relevant information,
and generate AI-powered document summaries.

## Features

- PDF upload and automatic text extraction
- Intelligent semantic document search
- Vector embeddings using Sentence Transformers
- FAISS-based similarity search
- Gemini AI-powered question answering
- AI document summarization
- Page-level source references
- Similarity scores
- Downloadable document summaries
- Automatic retry mechanism for temporary server errors
- Professional dark-themed dashboard
- User permission for cloud AI processing

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web interface |
| PyMuPDF | PDF text extraction |
| Sentence Transformers | Text embeddings |
| MiniLM | Pretrained embedding model |
| FAISS | Vector similarity search |
| Google Gemini API | AI answer generation |
| PyTorch | Model execution |
| Python-dotenv | API key management |

## System Architecture

PDF Upload
    |
Text Extraction
    |
Text Chunking
    |
Sentence Transformers
    |
FAISS Vector Index
    |
Relevant Context Retrieval
    |
Gemini AI
    |
Generated Answer and Source References

## Installation

1. Install Python 3.12.

2. Download or clone this repository.

3. Create a virtual environment.

       py -m venv venv

4. Activate the environment on Windows.

       .\venv\Scripts\Activate.ps1

5. Install the required dependencies.

       python -m pip install -r requirements.txt

6. Create a .env file in the project folder.

       GEMINI_API_KEY=your_api_key_here

   Get your own API key from Google AI Studio.

7. Run the application.

       python -m streamlit run app.py

8. Open http://127.0.0.1:8501 in your browser.

## Project Structure

    DocuMind-AI/
    |-- app.py
    |-- ai_engine.py
    |-- vector_store.py
    |-- requirements.txt
    |-- README.md
    |-- .gitignore
    |-- .streamlit/
        |-- config.toml

## Privacy and Security

- API keys are stored in environment variables.
- Local semantic search does not require Gemini.
- Document content is sent to Gemini only with user permission.
- Confidential documents should not be sent to cloud AI services.

## Limitations

- Gemini generation requires internet access.
- API rate limits and temporary server errors may occur.
- Scanned PDFs without readable text are not supported.
- AI-generated responses may contain inaccuracies.
- The embedding model requires an initial download.

## Future Enhancements

- Multiple document search
- OCR support for scanned PDFs
- Conversational chat history
- Offline summarization
- Cloud deployment

## Author

Developed as an AI and NLP portfolio project.
