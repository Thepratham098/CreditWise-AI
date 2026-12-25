
import os

from dotenv import load_dotenv
from groq import Groq
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

load_dotenv()


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

DB_PATH = "qdrant_db"
COLLECTION_NAME = "loan_policies"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

TOP_K = 5
MIN_RELEVANCE_SCORE = 0.25

# Categories of the original documents
LEGACY_CATEGORIES = {
    "loan_policy.pdf": "personal",
    "home_loan_policy.pdf": "home"
}


# --------------------------------------------------
# INITIALIZE CLIENTS
# --------------------------------------------------

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env")

groq_client = Groq(api_key=api_key)

embedding_model = SentenceTransformer(EMBEDDING_MODEL)


# --------------------------------------------------
# IDENTIFY LOAN CATEGORY
# --------------------------------------------------

def identify_loan_type(question):
    """Identify the loan category mentioned in a question."""

    question = question.lower()

    keywords = {
        "personal": [
            "personal loan",
            "personal loans"
        ],
        "home": [
            "home loan",
            "home loans",
            "housing loan",
            "housing loans"
        ],
        "car": [
            "car loan",
            "car loans",
            "auto loan",
            "auto loans",
            "vehicle loan",
            "vehicle loans"
        ]
    }

    detected_categories = []

    for category, terms in keywords.items():

        if any(term in question for term in terms):
            detected_categories.append(category)

    if detected_categories:
        return detected_categories

    return None


# --------------------------------------------------
# RETRIEVE DOCUMENTS
# --------------------------------------------------

def retrieve_documents(question, limit=TOP_K):
    """Retrieve relevant passages from indexed PDF documents."""

    allowed_categories = identify_loan_type(question)

    query_vector = embedding_model.encode(
        question,
        normalize_embeddings=True
    ).tolist()

    client = QdrantClient(path=DB_PATH)

    try:

        results = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=50,
            with_payload=True
        )

        retrieved_chunks = []

        for point in results.points:

            if point.score < MIN_RELEVANCE_SCORE:
                continue

            payload = point.payload or {}

            source = payload.get(
                "source",
                "Unknown document"
            )

            # Read category from uploaded document metadata.
            # Fall back to the original document filenames.
            category = payload.get(
                "category",
                LEGACY_CATEGORIES.get(source, "other")
            )

            # Filter documents by requested loan category.
            if (
                allowed_categories is not None
                and category not in allowed_categories
            ):
                continue

            text = payload.get("text", "")

            if not text.strip():
                continue

            retrieved_chunks.append({
                "text": text,
                "source": source,
                "page": payload.get("page", "Unknown"),
                "category": category,
                "score": round(point.score, 4)
            })

        return retrieved_chunks[:limit]

    finally:
        client.close()


# --------------------------------------------------
# GENERATE ANSWER
# --------------------------------------------------

def generate_answer(question, context):
    """Generate a grounded and easy-to-understand answer."""

    prompt = f"""
You are CreditWise AI, a professional and friendly
loan document assistant.

Your responsibility is to explain loan-related information
accurately using the supplied document context.

STRICT ACCURACY RULES:

1. Use ONLY information found in the supplied context.
2. Never invent loan conditions, interest rates or eligibility rules.
3. Never guarantee loan approval.
4. Clearly distinguish personal loans from home loans.
5. Never treat a loan agreement as a general eligibility policy.
6. Clearly identify illustrative or sample policies.
7. If information is missing, say that it is not available.
8. If documents conflict, explain the conflict.
9. Do not assume that rules for one loan type apply to another.
10. Preserve figures, dates and financial amounts accurately.
11. Do not silently change or guess unclear currency symbols.
12. Do not claim that a condition applies to all applicants
    unless the document explicitly supports that claim.
13. Distinguish between information from different documents.

ANSWER STYLE:

1. Start with a direct answer.
2. Use simple, natural English.
3. Explain financial terminology in everyday language.
4. Use short paragraphs and bullet points.
5. Highlight important figures and conditions.
6. Avoid unnecessary repetition.
7. Keep the answer professional but friendly.

RESPONSE FORMAT:

**Answer**
Give the direct answer.

**Explanation**
Explain the information in simple language.

**Important points**
Mention relevant limitations or exceptions.

Only include sections that are useful.
Do not force unnecessary sections into every answer.

MISSING INFORMATION:

If the documents do not contain enough information,
clearly state:

"I couldn't find sufficient information about this
in the available loan documents."

Do not fill missing information using outside knowledge.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}
"""

    response = groq_client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a factual, careful and "
                    "easy-to-understand loan document assistant."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_completion_tokens=1000
    )

    return response.choices[0].message.content


# --------------------------------------------------
# COMPLETE RAG PIPELINE
# --------------------------------------------------

def answer_question(question):
    """Run retrieval and answer generation."""

    documents = retrieve_documents(question)

    if not documents:
        return {
            "answer": (
                "I couldn't find sufficiently relevant information "
                "in the available loan documents. "
                "Please check whether the relevant loan policy "
                "or agreement has been added."
            ),
            "sources": []
        }

    context_parts = []

    for index, doc in enumerate(documents, start=1):

        context_parts.append(
            f"""
PASSAGE {index}

Source: {doc['source']}
Category: {doc['category']}
Page: {doc['page']}

Content:
{doc['text']}
"""
        )

    context = "\n\n".join(context_parts)

    answer = generate_answer(
        question,
        context
    )

    # Collect unique sources
    sources = []

    for doc in documents:

        source = {
            "source": doc["source"],
            "page": doc["page"],
            "score": doc["score"]
        }

        if source not in sources:
            sources.append(source)

    return {
        "answer": answer,
        "sources": sources
    }


# --------------------------------------------------
# COMMAND-LINE INTERFACE
# --------------------------------------------------

if __name__ == "__main__":

    print("\n================================")
    print("         CREDITWISE AI")
    print("================================")

    while True:

        question = input(
            "\nAsk a question (type exit to quit): "
        )

        if question.strip().lower() == "exit":
            print("\nGoodbye!")
            break

        if not question.strip():
            continue

        try:

            result = answer_question(question)

            print("\nCreditWise AI:")
            print(result["answer"])

            print("\nSources:")

            if result["sources"]:

                for source in result["sources"]:

                    print(
                        f"- {source['source']} | "
                        f"Page {source['page']} | "
                        f"Score: {source['score']}"
                    )

            else:
                print("No relevant sources found.")

        except Exception as error:

            print(f"\nError: {error}")
