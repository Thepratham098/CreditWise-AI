# ◈ CreditWise AI
### AI-Powered Loan Policy Assistant Using Retrieval-Augmented Generation (RAG)

**CreditWise AI** is an intelligent loan-document assistant that helps users understand lending policies, eligibility requirements, repayment conditions, and other loan-related information through natural-language conversations.

Built using **Retrieval-Augmented Generation (RAG)**, the application retrieves relevant information from indexed PDF documents and uses a Large Language Model to generate contextual answers grounded in the available document content.

The goal is simple: make complex loan documentation easier to search, understand, and navigate.

---

## ✨ Key Features

- **AI-Powered Question Answering:** Ask natural-language questions about loan policies and agreements.
- **Retrieval-Augmented Generation:** Retrieves relevant document passages before generating answers.
- **Multiple Loan Categories:** Supports personal, home, and car loan document categories, along with other documents.
- **Semantic Search:** Uses Sentence Transformers to convert document passages and questions into vector embeddings.
- **Source References:** Displays supporting PDF filenames and page numbers alongside generated answers.
- **PDF Document Management:** Upload and index additional PDF documents through the application.
- **Knowledge Base Analytics:** View indexed documents, searchable chunks, pages, and category distribution.
- **Conversational Interface:** Ask follow-up questions through an interactive chat interface.
- **Grounded Responses:** Instructs the language model to avoid inventing information when the indexed documents do not contain an answer.

---

## 🖥️ Application Overview

### 1. Knowledge Dashboard
Monitor the document knowledge base through an overview of indexed documents, chunks, pages, and category distribution.

### 2. AI Assistant
Ask questions about loan documents and receive natural-language responses with supporting source references.

### 3. Document Library
Upload PDF files, assign loan categories, and add their extracted content to the searchable knowledge base.

---

## 🏗️ System Architecture

```text
                 USER
                   |
                   v
          Streamlit Web Interface
                   |
                   v
             User Question
                   |
                   v
          Loan Category Detection
                   |
                   v
          Sentence Transformer
          all-MiniLM-L6-v2
                   |
                   v
             Query Embedding
                   |
                   v
          Qdrant Vector Database
                   |
                   v
          Semantic Retrieval
                   |
                   v
          Relevant PDF Passages
                   |
                   v
             Groq LLM API
                   |
                   v
          Context-Grounded Answer
                   |
                   v
          Answer + Source References
```

### Document Ingestion Pipeline

```text
        PDF Documents
              |
              v
         PyMuPDF
              |
              v
       Text Extraction
              |
              v
     Recursive Text Splitter
       Chunk: 500 characters
       Overlap: 80 characters
              |
              v
    Sentence Transformer Embeddings
              |
              v
        Qdrant Database
              |
              v
       Searchable Knowledge Base
```

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM API | Groq |
| Language Model | `openai/gpt-oss-120b` (default configuration) |
| Embedding Model | `sentence-transformers/all-MiniLM-L6-v2` |
| Vector Database | Qdrant |
| PDF Processing | PyMuPDF |
| Text Splitting | LangChain Text Splitters |
| Environment Management | python-dotenv |
| Data Processing | Pandas |

---

## 📂 Project Structure

```text
CreditWise-AI/
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   └── PDF documents
│
├── app.py
├── app_backup.py
├── document_manager.py
├── ingest.py
├── ingest_backup.py
├── rag.py
├── style.css
├── requirements.txt
├── .gitignore
└── .env
```

**Note:** The local PDF collection, `.env`, virtual environment, and Qdrant database are excluded from version control.

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.11 or later recommended
- Git
- A Groq API key
- Internet connection for API access and initial embedding-model download

### 1. Clone the repository

```bash
git clone https://github.com/Thepratham098/CreditWise-AI.git

cd CreditWise-AI
```

### 2. Create a virtual environment

**Windows:**

```powershell
python -m venv venv

.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python -m venv venv

source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Replace the placeholder with your own Groq API key.

**Never commit your `.env` file or expose your API key publicly.**

### 5. Add PDF documents

Create a `data/` directory and place your loan policy or agreement PDFs inside it.

You can also upload PDFs through the application's Documents interface.

### 6. Start the application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

---

## 📚 How It Works

### 1. Document Processing
PDF files are processed using PyMuPDF to extract text from individual pages.

### 2. Text Chunking
Extracted content is divided into smaller overlapping chunks using LangChain's `RecursiveCharacterTextSplitter`.

Current configuration:

- Chunk size: 500 characters
- Chunk overlap: 80 characters

### 3. Embedding Generation
The `all-MiniLM-L6-v2` Sentence Transformer converts each text chunk into a numerical vector representation.

### 4. Vector Storage
Embeddings and associated metadata, including document name, page number, and category, are stored in a local Qdrant collection.

### 5. Semantic Retrieval
When a user submits a question, CreditWise AI:

- Identifies the requested loan category when applicable.
- Generates an embedding for the question.
- Searches the Qdrant vector database.
- Filters retrieved passages using a relevance threshold.
- Selects the most relevant document passages.

### 6. Answer Generation
The retrieved passages are supplied to the Groq-hosted language model as context.

The model is instructed to answer using the provided information and acknowledge when sufficient information is unavailable.

### 7. Source Attribution
The application returns supporting document names and page numbers with the generated answer.

---

## 🔍 Example Questions

Try asking CreditWise AI:

- What is the minimum income required for a personal loan?
- What documents are required for a home loan?
- Explain the repayment conditions mentioned in the car loan agreement.
- What happens if a borrower misses an EMI payment?
- What is the maximum loan amount mentioned in the policy?

The quality and availability of answers depend on the documents indexed in the knowledge base.

---

## 🔐 Security and Data Handling

- API credentials are stored in environment variables.
- Local environment files are excluded using `.gitignore`.
- The Qdrant database is stored locally.
- PDF files and local database files are not included in the GitHub repository by default.

For production deployment, additional authentication, access controls, secure document storage, and API usage safeguards should be implemented.

---

## ⚠️ Limitations

- Answers are limited by the quality and completeness of indexed PDF documents.
- Scanned PDFs without an extractable text layer may require OCR processing.
- Semantic retrieval can occasionally miss relevant passages.
- Generated answers may still contain inaccuracies and should be checked against their cited sources.
- The current application uses a local Qdrant database and is designed as a development/demo application.

**Disclaimer:** CreditWise AI is an experimental document-understanding tool. It does not provide professional financial, legal, or lending advice. Always verify important financial decisions against the original documents and the relevant lender.

---

## 🚀 Future Improvements

Potential enhancements include:

- OCR support for scanned PDF documents.
- Advanced hybrid search combining semantic and keyword retrieval.
- Improved retrieval evaluation and relevance ranking.
- Document comparison across multiple loan providers.
- User authentication and personalized workspaces.
- Cloud-based vector database deployment.
- Automated document summarization.
- More detailed retrieval and answer-quality evaluation.
- Production-ready deployment and monitoring.

---

## 👨‍💻 Author

**Prathamesh R. Bansod**

B.Tech — Artificial Intelligence and Machine Learning

- GitHub: [@Thepratham098](https://github.com/Thepratham098)
- Project: [CreditWise AI](https://github.com/Thepratham098/CreditWise-AI)

---

## ⭐ Support

If you find this project interesting, consider giving the repository a star!

**Built with Python, RAG, and a focus on making financial documents easier to understand.**

