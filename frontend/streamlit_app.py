
import os
import requests
import streamlit as st


# ============================================================
# CONFIGURATION
# ============================================================

API_URL = os.getenv(
    "RAG_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

# Large documents can take several minutes to parse, embed and index.
# Override with RAG_UPLOAD_TIMEOUT_SECONDS in the environment if needed.
UPLOAD_TIMEOUT_SECONDS = int(
    os.getenv("RAG_UPLOAD_TIMEOUT_SECONDS", "1800")
)

st.set_page_config(
    page_title="RAG | Document Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# DESIGN SYSTEM
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

/* Use Streamlit's active theme tokens instead of hard-coded light colors. */
:root {
    --rag-primary: #5B5CE2;
    --rag-primary-hover: #4546C7;
    --rag-accent: #8B5CF6;
    --rag-border: var(--border-color, rgba(128,128,128,.25));
    --rag-surface: var(--secondary-background-color);
    --rag-bg: var(--background-color);
    --rag-text: var(--text-color);
    --rag-muted: color-mix(in srgb, var(--text-color) 68%, transparent);
}

html, body, [class*="css"], .stApp {
    font-family: 'DM Sans', sans-serif;
}
.stApp, [data-testid="stAppViewContainer"] {
    background: var(--rag-bg);
    color: var(--rag-text);
}
.stApp p, .stApp li, .stApp label, .stApp span,
.stApp [data-testid="stMarkdownContainer"] {
    color: var(--rag-text);
}
h1, h2, h3, h4 {
    font-family: 'Manrope', sans-serif;
    color: var(--rag-text);
}
.block-container {
    max-width: 1440px;
    padding-top: 1.8rem;
    padding-bottom: 5rem;
}
[data-testid="stSidebar"] {
    background: var(--rag-surface);
    border-right: 1px solid var(--rag-border);
}
[data-testid="stSidebar"] > div:first-child {
    padding: 1.4rem 1rem;
}
.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 0 24px;
}
.brand-symbol {
    height: 43px; width: 43px; border-radius: 13px;
    display: flex; align-items: center; justify-content: center;
    color: #fff !important; font-size: 24px; font-weight: 800;
    background: linear-gradient(135deg,#5557DC,#9365EE);
    box-shadow: 0 5px 15px rgba(91,92,226,.24);
}
.brand-name {
    color: var(--rag-text) !important;
    font-size: 24px; font-family: 'Manrope', sans-serif;
    font-weight: 800; letter-spacing: -1px;
}
.brand-subtitle {
    font-size: 11px; color: var(--rag-muted) !important;
    letter-spacing: 1.1px; text-transform: uppercase;
}
.hero {
    background: linear-gradient(115deg,#4546C7 0%,#6965E8 55%,#9268EC 100%);
    border-radius: 23px; padding: 34px; color: #fff !important;
    margin-bottom: 25px; box-shadow: 0 12px 32px rgba(82,77,200,.16);
}
.hero, .hero * { color: #fff !important; }
.hero-kicker {
    font-size: 12px; letter-spacing: 1.7px; font-weight: 700;
    text-transform: uppercase; opacity: .9;
}
.hero-title {
    font-family: 'Manrope', sans-serif; font-size: clamp(30px,4vw,43px);
    font-weight: 800; line-height: 1.2; margin: 13px 0 10px;
    letter-spacing: -1.5px;
}
.hero-copy { font-size: 15px; opacity: .94; max-width: 650px; line-height: 1.7; }
.section-heading {
    font-family: 'Manrope', sans-serif; font-size: 19px;
    font-weight: 800; color: var(--rag-text) !important; margin: 20px 0 5px;
}
.section-caption, .small-muted {
    color: var(--rag-muted) !important; font-size: 13px; margin-bottom: 15px;
}
.metric {
    background: var(--rag-surface); border: 1px solid var(--rag-border);
    border-radius: 15px; padding: 17px 19px;
    box-shadow: 0 3px 12px rgba(25,36,58,.04);
}
.metric-label {
    color: var(--rag-muted) !important; font-size: 11px; font-weight: 700;
    letter-spacing: .8px; text-transform: uppercase;
}
.metric-value {
    color: var(--rag-text) !important; font-size: 28px;
    font-weight: 800; margin-top: 5px;
}
.stButton > button {
    background: var(--rag-primary); color: #fff !important;
    border: 1px solid var(--rag-primary); border-radius: 11px;
    min-height: 42px; font-weight: 700; transition: .2s ease;
}
.stButton > button p, .stButton > button span { color: #fff !important; }
.stButton > button:hover {
    background: var(--rag-primary-hover); border-color: var(--rag-primary-hover);
    color: #fff !important; box-shadow: 0 5px 15px rgba(91,92,226,.18);
}
.stButton > button:disabled {
    opacity: .55; color: #fff !important;
}
.stTextInput input, .stTextArea textarea,
[data-testid="stChatInput"] textarea {
    background: var(--rag-surface) !important;
    color: var(--rag-text) !important;
    border: 1px solid var(--rag-border) !important;
    border-radius: 11px !important;
    caret-color: var(--rag-text) !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder {
    color: var(--rag-muted) !important; opacity: 1 !important;
}
[data-baseweb="select"] > div {
    background: var(--rag-surface) !important;
    border-color: var(--rag-border) !important;
    color: var(--rag-text) !important;
}
[data-baseweb="select"] input, [data-baseweb="select"] span {
    color: var(--rag-text) !important;
}
[data-testid="stFileUploader"] {
    background: var(--rag-surface);
    border: 1px dashed var(--rag-border);
    border-radius: 14px; padding: 10px;
}
[data-testid="stFileUploader"] * { color: var(--rag-text) !important; }
[data-testid="stChatMessage"] {
    background: var(--rag-surface) !important;
    border: 1px solid var(--rag-border);
    border-radius: 17px; padding: 17px; margin: 12px 0;
    box-shadow: 0 3px 12px rgba(25,36,58,.04);
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
[data-testid="stChatMessage"] code {
    color: var(--rag-text) !important; line-height: 1.75;
}
[data-testid="stChatInput"] {
    background: var(--rag-surface) !important;
    border: 1px solid var(--rag-border) !important;
    border-radius: 18px !important;
    box-shadow: 0 8px 28px rgba(0,0,0,.12);
}
[data-testid="stChatInput"] textarea {
    min-height: 54px !important;
    max-height: 8rem !important; /* roughly 4–5 lines */
    overflow-y: auto !important;
    resize: none !important;
    padding: 12px 16px !important;
    font-size: 15px !important;
    line-height: 1.5 !important;
    box-sizing: border-box !important;
}
[data-testid="stChatInput"] button {
    border-radius: 50% !important;
}
[data-testid="stExpander"] {
    background: var(--rag-surface);
    border: 1px solid var(--rag-border); border-radius: 12px;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span {
    color: var(--rag-text) !important; font-weight: 600;
}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
    color: var(--rag-text) !important;
}
.stAlert { border-radius: 12px; }
hr { border-color: var(--rag-border) !important; }
.source-box {
    background: color-mix(in srgb, var(--rag-primary) 9%, var(--rag-surface));
    border: 1px solid var(--rag-border); border-radius: 12px;
    padding: 13px; margin: 8px 0;
}
.source-box strong { color: var(--rag-text) !important; font-size: 13px; }
.source-box small { color: var(--rag-muted) !important; font-size: 12px; }


/* Keep code blocks readable in both Streamlit themes. */
.stApp pre, .stApp code {
    color: var(--rag-text);
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# API CLIENT
# ============================================================

class RAGAPI:

    def __init__(self, base_url):
        self.base_url = base_url

    def get(self, path):
        response = requests.get(
            f"{self.base_url}{path}",
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    def upload(self, uploaded_files):
        """Upload files using the FastAPI `files` form field."""
        files_payload = [
            (
                "files",
                (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type or "application/octet-stream"
                )
            )
            for uploaded_file in uploaded_files
        ]

        response = requests.post(
            f"{self.base_url}/documents/upload",
            files=files_payload,
            timeout=UPLOAD_TIMEOUT_SECONDS
        )
        response.raise_for_status()
        return response.json()

    def delete(self, document_id):
        response = requests.delete(
            f"{self.base_url}/documents/{document_id}",
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    def chat(self, question, document_ids, top_k=5):
        response = requests.post(
            f"{self.base_url}/chat",
            json={
                "question": question,
                "document_ids": document_ids,
                "top_k": top_k
            },
            timeout=180
        )
        response.raise_for_status()
        return response.json()


api = RAGAPI(API_URL)


# ============================================================
# SESSION STATE
# ============================================================

defaults = {
    "messages": [],
    "selected_documents": [],
    "pending_question": None,
    "upload_widget_version": 0,
    "last_upload_results": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_error(error):

    if isinstance(error, requests.HTTPError):
        try:
            return error.response.json().get(
                "detail",
                error.response.text
            )
        except Exception:
            return str(error)

    if isinstance(error, requests.ConnectionError):
        return "Cannot connect to the backend. Start FastAPI first."

    if isinstance(error, requests.Timeout):
        return "The request took too long. Please try again."

    return str(error)


def get_sources(sources):

    if not sources:
        return

    # Group retrieved passages by document
    grouped_sources = {}

    for source in sources:

        filename = source.get(
            "filename",
            "Unknown document"
        )

        if filename not in grouped_sources:
            grouped_sources[filename] = []

        grouped_sources[filename].append(source)

    with st.expander(
        f"📚 View supporting documents ({len(grouped_sources)})",
        expanded=False
    ):

        for filename, passages in grouped_sources.items():

            st.markdown(f"**📄 {filename}**")

            for passage in passages:

                pages = passage.get(
                    "page_numbers",
                    "Not available"
                )

                score = passage.get("similarity_score")

                if isinstance(score, (int, float)):
                    st.caption(
                        f"Page: {pages} · Similarity: {score:.3f}"
                    )
                else:
                    st.caption(f"Page: {pages}")

                content = passage.get("text", "")

                if content:
                    with st.container(border=True):
                        st.write(content)

            st.divider()


def get_document_list():

    result = api.get("/documents")
    return result.get("documents") or []


# ============================================================
# LOAD DOCUMENTS
# ============================================================

try:
    documents = get_document_list()
    backend_online = True

except requests.RequestException as error:
    documents = []
    backend_online = False
    backend_error = get_error(error)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("""
    <div class="brand">
        <div class="brand-symbol">✦</div>
        <div>
            <div class="brand-name">RAG</div>
            <div class="brand-subtitle">Document Intelligence</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if backend_online:
        st.success("●  Connected to RAG engine")
    else:
        st.error("●  Backend unavailable")
        st.caption(backend_error)

    st.divider()

    st.markdown("### Knowledge library")

    st.caption(
        "Upload and manage your documents."
    )

    st.metric(
        "Indexed documents",
        len(documents)
    )

    with st.expander("＋ Upload documents", expanded=False):

        uploaded_files = st.file_uploader(
            "Choose one or more documents",
            type=[
                "pdf", "docx", "pptx", "xlsx",
                "csv", "html", "htm", "md",
                "png", "jpg", "jpeg", "tiff", "bmp"
            ],
            accept_multiple_files=True,
            key=f"rag_upload_{st.session_state.upload_widget_version}"
        )

        # Keep the last batch summary visible after the uploader is reset.
        for upload_item in st.session_state.last_upload_results:
            if upload_item["status"] == "success":
                st.success(upload_item["message"])
            else:
                st.error(upload_item["message"])

        if st.button(
            "Upload and process",
            use_container_width=True,
            disabled=not uploaded_files or not backend_online
        ):
            total_files = len(uploaded_files)
            successful = 0
            failed = 0
            total_chunks = 0
            batch_results = []
            st.session_state.last_upload_results = []

            progress = st.progress(0, text="Preparing uploads...")
            status_area = st.container()

            # Upload one file per API request so the UI can report each
            # completed file immediately instead of waiting for the whole batch.
            for index, uploaded_file in enumerate(uploaded_files, start=1):
                progress.progress(
                    (index - 1) / total_files,
                    text=f"Processing {index} of {total_files}: {uploaded_file.name}"
                )

                try:
                    result = api.upload([uploaded_file])

                    # Support both the multi-file response and single-file response.
                    file_results = result.get("results") or [result]
                    file_result = file_results[0] if file_results else result

                    if file_result.get("status") == "indexed":
                        successful += 1
                        chunks = file_result.get("total_chunks", 0)
                        total_chunks += chunks
                        success_message = (
                            f"{uploaded_file.name}: indexed successfully "
                            f"({chunks} chunks)."
                        )
                        batch_results.append({
                            "status": "success",
                            "message": success_message
                        })
                        with status_area:
                            st.success(success_message)
                    else:
                        failed += 1
                        error_message = file_result.get(
                            "error", "Processing failed"
                        )
                        failure_message = f"{uploaded_file.name}: {error_message}"
                        batch_results.append({
                            "status": "error",
                            "message": failure_message
                        })
                        with status_area:
                            st.error(failure_message)

                except requests.RequestException as error:
                    failed += 1
                    failure_message = f"{uploaded_file.name}: {get_error(error)}"
                    batch_results.append({
                        "status": "error",
                        "message": failure_message
                    })
                    with status_area:
                        st.error(failure_message)
                except Exception as error:
                    failed += 1
                    failure_message = f"{uploaded_file.name}: {str(error)}"
                    batch_results.append({
                        "status": "error",
                        "message": failure_message
                    })
                    with status_area:
                        st.error(failure_message)

                progress.progress(
                    index / total_files,
                    text=f"Completed {index} of {total_files} files"
                )

            if successful:
                st.success(
                    f"Upload completed: {successful} of {total_files} file(s) "
                    f"indexed, containing {total_chunks} chunks."
                )
            if failed:
                st.warning(f"{failed} file(s) could not be indexed.")

            # Preserve per-file outcomes across rerun, then reset the uploader.
            st.session_state.last_upload_results = batch_results
            st.session_state.upload_widget_version += 1
            st.rerun()

    st.divider()

    st.markdown("### Conversation context")

    st.caption(
        "Choose exactly which documents the assistant can search."
    )

    # Unique labels allow duplicate filenames
    document_options = {
        (
            f"{doc.get('filename', 'Unknown')} "
            f"· {doc.get('document_id', '')[:8]}"
        ): doc.get("document_id")
        for doc in documents
    }

    valid_ids = set(document_options.values())

    st.session_state.selected_documents = [
        item
        for item in st.session_state.selected_documents
        if item in valid_ids
    ]

    previous_selection = list(
        st.session_state.selected_documents
    )

    selected_labels = [
        label
        for label, document_id in document_options.items()
        if document_id in previous_selection
    ]

    chosen_labels = st.multiselect(
        "Select documents",
        options=list(document_options.keys()),
        default=selected_labels,
        key="document_selector"
    )

    chosen_ids = [
        document_options[label]
        for label in chosen_labels
    ]

    if chosen_ids != previous_selection:

        st.session_state.selected_documents = chosen_ids
        st.session_state.messages = []

    st.info(
        f"{len(chosen_ids)} document(s) in current context."
    )

    st.divider()

    st.markdown("### Manage documents")

    for doc in documents:

        filename = doc.get("filename", "Unknown")
        document_id = doc.get("document_id")

        with st.expander(filename):

            st.caption(
                f"{doc.get('total_chunks', 0)} indexed chunks"
            )

            if st.button(
                "Delete document",
                key=f"delete_{document_id}",
                use_container_width=True
            ):

                try:
                    api.delete(document_id)

                    st.session_state.selected_documents = [
                        item
                        for item in st.session_state.selected_documents
                        if item != document_id
                    ]

                    st.session_state.messages = []

                    st.rerun()

                except requests.RequestException as error:
                    st.error(get_error(error))

    st.divider()

    if st.button(
        "＋ New chat",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()

    st.caption("Powered by Docling · ChromaDB · Gemini")


# ============================================================
# MAIN HEADER
# ============================================================

st.markdown("""
<div class="hero">
    <div class="hero-kicker">✦ Your intelligent document assistant</div>
    <div class="hero-title">Ask your documents.<br>Get meaningful answers.</div>
    <div class="hero-copy">
        Bring your documents together, explore their contents,
        and get answers grounded in the knowledge you select.
    </div>
</div>
""", unsafe_allow_html=True)


# ============================================================
# WORKSPACE METRICS
# ============================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        f"""
        <div class="metric">
            <div class="metric-label">Documents available</div>
            <div class="metric-value">{len(documents)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        f"""
        <div class="metric">
            <div class="metric-label">Selected for chat</div>
            <div class="metric-value">{len(st.session_state.selected_documents)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        f"""
        <div class="metric">
            <div class="metric-label">Messages in chat</div>
            <div class="metric-value">{len(st.session_state.messages)}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


st.markdown(
    '<div class="section-heading">Your conversation</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-caption">Answers are restricted to the documents selected in your sidebar.</div>',
    unsafe_allow_html=True
)


# ============================================================
# CONTEXT STATUS
# ============================================================

if not st.session_state.selected_documents:

    st.info(
        "Choose one or more documents from the sidebar to begin."
    )


# ============================================================
# PROCESS A PENDING QUESTION
# ============================================================

# Form submissions and suggested prompts set pending_question and trigger
# a rerun. Process the request before rendering history so the completed
# answer appears in the conversation area above the fixed composer.

question_to_process = st.session_state.pending_question
st.session_state.pending_question = None

if question_to_process:
    current_document_ids = list(st.session_state.selected_documents)

    st.session_state.messages.append({
        "role": "user",
        "content": question_to_process
    })

    try:
        with st.spinner(
            "Searching selected documents and preparing your answer..."
        ):
            result = api.chat(
                question=question_to_process,
                document_ids=current_document_ids,
                top_k=5
            )

        answer = result.get("answer", "No answer was generated.")
        sources = result.get("sources") or []

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources
        })

    except requests.RequestException as error:
        error_message = get_error(error)
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"Request failed: {error_message}",
            "sources": []
        })

    except Exception as error:
        error_message = str(error)
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"Unexpected error: {error_message}",
            "sources": []
        })


# ============================================================
# CHAT HISTORY
# ============================================================

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant":
            get_sources(message.get("sources", []))


# ============================================================
# SUGGESTED PROMPTS
# ============================================================

if (
    not st.session_state.messages
    and st.session_state.selected_documents
):
    st.markdown("**Try one of these questions**")

    prompts = [
        "Summarize the selected documents",
        "What are the key requirements?",
        "Identify the important risks",
        "Explain the main concepts"
    ]

    prompt_cols = st.columns(2)

    for index, prompt in enumerate(prompts):
        with prompt_cols[index % 2]:
            if st.button(
                prompt,
                key=f"prompt_{index}",
                use_container_width=True
            ):
                st.session_state.pending_question = prompt
                st.rerun()


# ============================================================
# CHATGPT-STYLE FIXED MESSAGE COMPOSER
# ============================================================

# Streamlit's native chat_input is pinned to the bottom of the app.
# It automatically accounts for the sidebar and viewport width, avoiding
# fragile fixed-position CSS that can overflow or overlap the sidebar.
user_prompt = st.chat_input(
    "Message RAG...",
    key="rag_chat_input",
    disabled=(
        not st.session_state.selected_documents
        or not backend_online
    )
)

if user_prompt and user_prompt.strip():
    st.session_state.pending_question = user_prompt.strip()
    st.rerun()
