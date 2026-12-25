import uuid
from pathlib import Path

import pymupdf
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient, models


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

DB_PATH = "qdrant_db"
COLLECTION_NAME = "loan_policies"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

DATA_PATH = Path("data")

CATEGORIES = ["personal", "home", "car", "other"]

LEGACY_CATEGORIES = {
    "loan_policy.pdf": "personal",
    "home_loan_policy.pdf": "home"
}


# --------------------------------------------------
# INITIALIZE MODEL AND SPLITTER
# --------------------------------------------------

embedding_model = SentenceTransformer(MODEL_NAME)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=80
)


# --------------------------------------------------
# ADD PDF DOCUMENT
# --------------------------------------------------

def add_pdf_document(pdf_path, category="other"):

    if category not in CATEGORIES:
        raise ValueError("Invalid document category.")

    pdf_path = Path(pdf_path)

    document = pymupdf.open(pdf_path)

    chunks = []

    for page_number, page in enumerate(document):

        text = page.get_text()

        if text.strip():

            page_chunks = splitter.split_text(text)

            for chunk in page_chunks:

                chunks.append({
                    "text": chunk,
                    "page": page_number + 1,
                    "source": pdf_path.name,
                    "category": category
                })

    document.close()

    if not chunks:
        raise ValueError("No readable text found in PDF.")

    texts = [chunk["text"] for chunk in chunks]

    embeddings = embedding_model.encode(
        texts,
        show_progress_bar=False
    )

    client = QdrantClient(path=DB_PATH)

    try:

        if not client.collection_exists(COLLECTION_NAME):

            client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=models.VectorParams(
                    size=384,
                    distance=models.Distance.COSINE
                )
            )

        points = []

        for chunk, embedding in zip(chunks, embeddings):

            points.append(
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding.tolist(),
                    payload=chunk
                )
            )

        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )

    finally:
        client.close()

    return {
        "filename": pdf_path.name,
        "chunks_added": len(chunks),
        "category": category
    }


# --------------------------------------------------
# GET DOCUMENT STATISTICS
# --------------------------------------------------

def get_document_stats():

    client = QdrantClient(path=DB_PATH)

    try:

        if not client.collection_exists(COLLECTION_NAME):

            return {
                "total_documents": 0,
                "total_chunks": 0,
                "total_pages": 0,
                "categories": {
                    category: {
                        "documents": 0,
                        "chunks": 0
                    }
                    for category in CATEGORIES
                },
                "documents": []
            }

        document_stats = {}

        offset = None

        while True:

            points, next_offset = client.scroll(
                collection_name=COLLECTION_NAME,
                limit=500,
                offset=offset,
                with_payload=True,
                with_vectors=False
            )

            for point in points:

                payload = point.payload or {}

                filename = payload.get("source", "Unknown")

                category = payload.get("category")

                if not category:
                    category = LEGACY_CATEGORIES.get(
                        filename,
                        "other"
                    )

                if category not in CATEGORIES:
                    category = "other"

                if filename not in document_stats:

                    document_stats[filename] = {
                        "filename": filename,
                        "category": category,
                        "chunks": 0,
                        "pages": set()
                    }

                document_stats[filename]["chunks"] += 1

                page_number = payload.get("page")

                if page_number is not None:
                    document_stats[filename]["pages"].add(
                        page_number
                    )

            if next_offset is None:
                break

            offset = next_offset

        categories = {
            category: {
                "documents": 0,
                "chunks": 0
            }
            for category in CATEGORIES
        }

        documents = []

        total_chunks = 0
        total_pages = 0

        for filename, data in document_stats.items():

            category = data["category"]

            chunks = data["chunks"]
            pages = len(data["pages"])

            categories[category]["documents"] += 1
            categories[category]["chunks"] += chunks

            total_chunks += chunks
            total_pages += pages

            documents.append({
                "filename": filename,
                "category": category,
                "chunks": chunks,
                "pages": pages
            })

        documents.sort(
            key=lambda item: item["filename"].lower()
        )

        return {
            "total_documents": len(documents),
            "total_chunks": total_chunks,
            "total_pages": total_pages,
            "categories": categories,
            "documents": documents
        }

    finally:
        client.close()
