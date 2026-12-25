
import html
from pathlib import Path

import pandas as pd
import streamlit as st

# Existing backend imports — intentionally unchanged
from rag import answer_question
from document_manager import add_pdf_document, get_document_stats


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CreditWise AI | Financial Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_PATH = Path("data")
DATA_PATH.mkdir(exist_ok=True)


# =========================================================
# FRONTEND HELPERS
# =========================================================

def ui(content):
    """Render frontend HTML without changing backend behaviour."""
    st.html(content)


def safe(value):
    return html.escape(str(value))


def load_styles():
    css_path = Path("style.css")

    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")
        st.html(f"<style>{css}</style>")
    else:
        st.warning("style.css was not found in the project directory.")


def render_page_header(eyebrow, title, description):
    ui(f"""
        <div class="page-header">
            <div class="eyebrow">{safe(eyebrow)}</div>
            <h1>{safe(title)}</h1>
            <p>{safe(description)}</p>
        </div>
    """)


def render_metric(label, value, caption, symbol):
    ui(f"""
        <div class="metric-card">
            <div class="metric-top">
                <span class="metric-symbol">{safe(symbol)}</span>
                <span class="metric-caption">{safe(caption)}</span>
            </div>
            <div class="metric-value">{safe(value)}</div>
            <div class="metric-label">{safe(label)}</div>
        </div>
    """)


def render_category_chart(title, categories, metric_key):
    values = {
        str(category): int(details.get(metric_key, 0))
        for category, details in categories.items()
    }

    maximum = max(values.values(), default=0)

    rows = []

    for category, value in values.items():
        percentage = (
            value / maximum * 100
            if maximum > 0 else 0
        )

        rows.append(f"""
            <div class="chart-row">
                <div class="chart-label">
                    <span>{safe(category.title())}</span>
                    <strong>{value:,}</strong>
                </div>
                <div class="chart-track">
                    <div class="chart-fill"
                         style="width:{percentage:.1f}%">
                    </div>
                </div>
            </div>
        """)

    ui(f"""
        <div class="surface-card chart-card">
            <div class="card-heading">{safe(title)}</div>
            {''.join(rows)}
        </div>
    """)


def render_sources(sources):
    if not sources:
        return

    unique_sources = {}

    for source in sources:
        if not isinstance(source, dict):
            continue

        source_name = source.get("source", "Unknown document")
        page_number = source.get("page", "N/A")

        unique_sources[(source_name, page_number)] = True

    if not unique_sources:
        return

    with st.expander("View supporting documents"):
        for source_name, page_number in unique_sources:
            st.markdown(
                f"**{safe(source_name)}** · Page {safe(page_number)}"
            )


def render_footer():
    ui("""
        <div class="app-footer">
            <span>◈ CREDITWISE AI</span>
            <p>Intelligent lending knowledge · Document-grounded AI</p>
        </div>
    """)


# =========================================================
# LOAD CSS
# =========================================================

load_styles()


# =========================================================
# SESSION STATE
# =========================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "active_page" not in st.session_state:
    st.session_state.active_page = "Overview"

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# =========================================================
# FETCH EXISTING ANALYTICS
# =========================================================

stats = None
analytics_available = False
analytics_error = None

try:
    stats = get_document_stats()
    analytics_available = True

except Exception as error:
    analytics_error = str(error)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    ui("""
        <div class="sidebar-brand">
            <div class="brand-mark">◈</div>
            <div>
                <div class="brand-name">
                    CreditWise<span>AI</span>
                </div>
                <div class="brand-caption">
                    FINANCIAL INTELLIGENCE
                </div>
            </div>
        </div>

        <div class="sidebar-section-label">
            WORKSPACE
        </div>
    """)

    page = st.radio(
        "Workspace navigation",
        ["Overview", "AI Assistant", "Documents"],
        key="active_page",
        label_visibility="collapsed"
    )

    ui("""
        <div class="sidebar-status">
            <div class="sidebar-section-label">
                SYSTEM STATUS
            </div>
            <div class="status-line">
                <span class="status-dot"></span>
                Knowledge base connected
            </div>
            <div class="status-caption">
                Local Qdrant vector database
            </div>
        </div>

        <div class="sidebar-bottom">
            <div class="sidebar-mini-mark">◈</div>
            <div>
                <strong>CreditWise AI</strong>
                <span>Built for smarter decisions</span>
            </div>
        </div>
    """)


# =========================================================
# OVERVIEW PAGE
# =========================================================

if page == "Overview":

    render_page_header(
        "YOUR INTELLIGENCE WORKSPACE",
        "Knowledge overview",
        "A clear view of your indexed lending documents and AI knowledge base."
    )

    document_count = (
        stats["total_documents"] if analytics_available else 0
    )
    chunk_count = (
        stats["total_chunks"] if analytics_available else 0
    )
    page_count = (
        stats["total_pages"] if analytics_available else 0
    )

    ui("""
        <div class="hero-panel">
            <div class="hero-content">
                <div class="hero-kicker">
                    <span class="hero-kicker-dot"></span>
                    CREDITWISE INTELLIGENCE
                </div>

                <h2>Your documents.<br>
                    One intelligent workspace.</h2>

                <p>
                    Explore loan policies, understand lending criteria,
                    and get answers grounded in your documents.
                </p>

                <div class="hero-pills">
                    <span>Document intelligence</span>
                    <span>AI-powered search</span>
                    <span>Evidence-based answers</span>
                </div>
            </div>

            <div class="hero-art">
                <div class="hero-orbit orbit-one"></div>
                <div class="hero-orbit orbit-two"></div>
                <div class="hero-core">◈</div>
                <div class="hero-art-label">AI KNOWLEDGE ENGINE</div>
            </div>
        </div>
    """)

    ui("""
        <div class="section-header">
            <div>
                <div class="section-eyebrow">AT A GLANCE</div>
                <div class="section-title">Knowledge base statistics</div>
            </div>
            <div class="live-label">
                <span class="status-dot"></span>
                LOCAL DATABASE
            </div>
        </div>
    """)

    if analytics_available:

        metric_columns = st.columns(3, gap="medium")

        with metric_columns[0]:
            render_metric(
                "Indexed documents",
                f"{document_count:,}",
                "PDF COLLECTION",
                "▤"
            )

        with metric_columns[1]:
            render_metric(
                "Knowledge chunks",
                f"{chunk_count:,}",
                "SEARCHABLE CONTENT",
                "◈"
            )

        with metric_columns[2]:
            render_metric(
                "Indexed pages",
                f"{page_count:,}",
                "PROCESSED PAGES",
                "▧"
            )

        ui("""
            <div class="section-header section-spaced">
                <div>
                    <div class="section-eyebrow">DOCUMENT INSIGHTS</div>
                    <div class="section-title">Knowledge distribution</div>
                </div>
            </div>
        """)

        categories = stats.get("categories", {})

        chart_left, chart_right = st.columns(2, gap="medium")

        with chart_left:
            render_category_chart(
                "Documents by category",
                categories,
                "documents"
            )

        with chart_right:
            render_category_chart(
                "Knowledge chunks by category",
                categories,
                "chunks"
            )

        ui("""
            <div class="section-header section-spaced">
                <div>
                    <div class="section-eyebrow">YOUR COLLECTION</div>
                    <div class="section-title">Recently indexed documents</div>
                </div>
            </div>
        """)

        if stats.get("documents"):

            document_data = pd.DataFrame(stats["documents"])

            document_data.columns = [
                "Document",
                "Category",
                "Chunks",
                "Indexed Pages"
            ]

            st.dataframe(
                document_data,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Your knowledge base is currently empty.")

    else:
        st.error(
            f"Unable to load analytics: {analytics_error}"
        )

    st.divider()

    action_col1, action_col2 = st.columns(2)

    with action_col1:
        if st.button(
            "Open AI Assistant →",
            type="primary",
            use_container_width=True
        ):
            st.session_state.active_page = "AI Assistant"
            st.rerun()

    with action_col2:
        if st.button(
            "Manage documents →",
            use_container_width=True
        ):
            st.session_state.active_page = "Documents"
            st.rerun()


# =========================================================
# AI ASSISTANT PAGE
# =========================================================

elif page == "AI Assistant":

    render_page_header(
        "CREDITWISE AI / ASSISTANT",
        "Ask. Understand. Decide.",
        "Ask questions about your loan documents and receive answers with supporting sources."
    )

    ui("""
        <div class="assistant-banner">
            <div class="assistant-icon">◈</div>
            <div>
                <strong>Your document-grounded AI assistant</strong>
                <p>
                    Answers are generated using relevant passages
                    from your indexed loan documents.
                </p>
            </div>
            <div class="assistant-online">
                <span class="status-dot"></span> READY
            </div>
        </div>
    """)

    top_left, top_right = st.columns([4, 1])

    with top_left:
        st.caption(
            "Ask about eligibility, income requirements, interest rates, "
            "repayment conditions, or loan documentation."
        )

    with top_right:
        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pending_question = None
            st.rerun()

    # Suggested questions for a new conversation

    if not st.session_state.messages:

        ui("""
            <div class="chat-welcome">
                <div class="chat-welcome-icon">✳</div>
                <h3>What would you like to understand?</h3>
                <p>
                    Start with a question or choose one of the examples below.
                </p>
            </div>
        """)

        suggestions = [
            "What is the minimum income required for a personal loan?",
            "What documents are required for a home loan?",
            "Explain the car loan repayment conditions.",
            "What are the eligibility criteria for a loan?"
        ]

        prompt_columns = st.columns(2, gap="small")

        for index, suggestion in enumerate(suggestions):

            with prompt_columns[index % 2]:

                if st.button(
                    suggestion,
                    key=f"suggestion_{index}",
                    use_container_width=True
                ):
                    st.session_state.pending_question = suggestion
                    st.rerun()

    # Existing conversation

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message["role"] == "assistant":
                render_sources(message.get("sources", []))

    # Chat input

    question = st.chat_input(
        "Ask CreditWise about your loan documents..."
    )

    if question is None and st.session_state.pending_question:
        question = st.session_state.pending_question
        st.session_state.pending_question = None

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching your loan knowledge base..."
            ):

                try:

                    # EXISTING RAG FUNCTION — UNCHANGED
                    result = answer_question(question)

                    answer = result["answer"]
                    sources = result.get("sources", [])

                    st.markdown(answer)
                    render_sources(sources)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except Exception as error:

                    error_message = (
                        f"Unable to generate an answer: {error}"
                    )

                    st.error(error_message)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_message,
                        "sources": []
                    })


# =========================================================
# DOCUMENT LIBRARY PAGE
# =========================================================

elif page == "Documents":

    render_page_header(
        "KNOWLEDGE MANAGEMENT",
        "Document library",
        "Upload, organise, and manage the documents that power your AI knowledge base."
    )

    ui("""
        <div class="upload-intro">
            <div class="upload-intro-icon">↥</div>
            <div>
                <strong>Expand your knowledge base</strong>
                <p>
                    Add a loan policy PDF and CreditWise AI will
                    process it into searchable knowledge.
                </p>
            </div>
        </div>
    """)

    with st.container(border=True):

        st.markdown("#### Add a new document")

        uploaded_file = st.file_uploader(
            "Choose a loan policy PDF",
            type=["pdf"],
            help="Upload a PDF file to add it to your knowledge base."
        )

        category = st.selectbox(
            "Select document category",
            ["personal", "home", "car", "other"],
            format_func=lambda value: value.title()
        )

        if st.button(
            "Upload and index document",
            type="primary",
            use_container_width=True,
            disabled=uploaded_file is None
        ):

            try:

                safe_filename = Path(uploaded_file.name).name
                save_path = DATA_PATH / safe_filename

                with open(save_path, "wb") as file:
                    file.write(uploaded_file.getvalue())

                with st.spinner(
                    "Extracting document text and creating embeddings..."
                ):

                    # EXISTING DOCUMENT MANAGER FUNCTION — UNCHANGED
                    result = add_pdf_document(
                        save_path,
                        category=category
                    )

                st.success(
                    f"{result['filename']} indexed successfully. "
                    f"{result['chunks_added']:,} chunks added."
                )

                st.rerun()

            except Exception as error:
                st.error(f"Document upload failed: {error}")

    ui("""
        <div class="section-header section-spaced">
            <div>
                <div class="section-eyebrow">KNOWLEDGE COLLECTION</div>
                <div class="section-title">Indexed documents</div>
            </div>
        </div>
    """)

    if analytics_available and stats.get("documents"):

        documents = pd.DataFrame(stats["documents"])

        documents.columns = [
            "Filename",
            "Category",
            "Chunks",
            "Indexed Pages"
        ]

        st.dataframe(
            documents,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Statistics reflect the indexed content stored in your local vector database."
        )

    elif analytics_available:
        st.info(
            "No indexed documents yet. Upload your first PDF above."
        )

    else:
        st.error(
            f"Unable to load document statistics: {analytics_error}"
        )

    if st.button("Refresh document library"):
        st.rerun()


# =========================================================
# FOOTER
# =========================================================

render_footer()
