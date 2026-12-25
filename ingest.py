
import os
import uuid
from pathlib import Path

import pymupdf
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient, models

# Configuration
DATA_PATH = Path("data")
DB_PATH = "qdrant_db"
COLLECTION_NAME = "loan_policies"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def ingest_documents():

    # Find all PDF files
    pdf_files = list(DATA_PATH.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            "No PDF files found inside the data folder."
        )

    print(f"Found {len(pdf_files)} PDF document(s).")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=80
    )

    chunks = []

    # Extract and split every PDF
    for pdf_path in pdf_files:

        print(f"\nProcessing: {pdf_path.name}")

        document = pymupdf.open(pdf_path)

        for page_number, page in enumerate(document, start=1):

            text = page.get_text().strip()

            if not text:
                continue

            page_chunks = splitter.split_text(text)

            for chunk in page_chunks:
                chunks.append({
                    "text": chunk,
                    "page": page_number,
                    "source": pdf_path.name
                })

        document.close()

    if not chunks:
        raise ValueError("No readable text found in the PDF documents.")

    print(f"\nTotal chunks created: {len(chunks)}")

    # Generate embeddings
    print("\nLoading embedding model...")

    embedding_model = SentenceTransformer(MODEL_NAME)

    texts = [chunk["text"] for chunk in chunks]

    embeddings = embedding_model.encode(
        texts,
        show_progress_bar=True,
        normalize_embeddings=True
    )

    vector_size = embeddings.shape[1]

    # Connect to Qdrant
    print("\nConnecting to Qdrant...")

    client = QdrantClient(path=DB_PATH)

    try:
        # Recreate collection with all documents
        if client.collection_exists(COLLECTION_NAME):
            client.delete_collection(COLLECTION_NAME)

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=models.Distance.COSINE
            )
        )

        # Prepare points
        points = []

        for chunk, embedding in zip(chunks, embeddings):

            points.append(
                models.PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding.tolist(),
                    payload=chunk
                )
            )

        # Store vectors
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )

        print("\nIngestion completed successfully!")
        print(f"PDF documents processed: {len(pdf_files)}")
        print(f"Total chunks stored: {len(points)}")

        print("\nDocuments indexed:")

        for pdf_path in pdf_files:
            print(f"- {pdf_path.name}")

    finally:
        client.close()


if __name__ == "__main__":
    ingest_documents()
