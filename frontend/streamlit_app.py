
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

:root {
    --primary: #5B5CE2;
    --primary-dark: #4546C7;
    --accent: #8B5CF6;
    --ink: #172033;
    --muted: #65728A;
    --border: #E5E9F2;
    --surface: #FFFFFF;
    --background: #F6F8FC;
}

.stApp {
    background: var(--background);
    color: var(--ink);
    font-family: 'DM Sans', sans-serif;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--ink);
}

h1, h2, h3, p, label, span {
    color: inherit;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif;
}

.block-container {
    max-width: 1440px;
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid var(--border);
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
    height: 43px;
    width: 43px;
    border-radius: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
    font-size: 24px;
    font-weight: 800;
    background: linear-gradient(135deg,#5557DC,#9365EE);
    box-shadow: 0 5px 15px rgba(91,92,226,.24);
}

.brand-name {
    color: #19243A;
    font-size: 24px;
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
    letter-spacing: -1px;
}

.brand-subtitle {
    font-size: 11px;
    color: #77839A;
    letter-spacing: 1.1px;
    text-transform: uppercase;
}

.hero {
    background: linear-gradient(115deg,#4546C7 0%,#6965E8 55%,#9268EC 100%);
    border-radius: 23px;
    padding: 34px;
    color: white;
    margin-bottom: 25px;
    box-shadow: 0 12px 32px rgba(82,77,200,.16);
}

.hero * {
    color: white !important;
}

.hero-kicker {
    font-size: 12px;
    letter-spacing: 1.7px;
    font-weight: 700;
    text-transform: uppercase;
    opacity: .88;
}

.hero-title {
    font-family: 'Manrope', sans-serif;
    font-size: clamp(30px,4vw,43px);
    font-weight: 800;
    line-height: 1.2;
    margin: 13px 0 10px;
    letter-spacing: -1.5px;
}

.hero-copy {
    font-size: 15px;
    opacity: .92;
    max-width: 650px;
    line-height: 1.7;
}

.section-heading {
    font-family: 'Manrope', sans-serif;
    font-size: 19px;
    font-weight: 800;
    color: #19243A;
    margin: 20px 0 5px;
}

.section-caption {
    color: #68758C;
    font-size: 13px;
    margin-bottom: 15px;
}

.metric {
    background: white;
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 17px 19px;
    box-shadow: 0 3px 12px rgba(25,36,58,.025);
}

.metric-label {
    color: #68758C;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: .8px;
    text-transform: uppercase;
}

.metric-value {
    color: #19243A;
    font-size: 28px;
    font-weight: 800;
    margin-top: 5px;
}

.stButton > button {
    background: #5B5CE2;
    color: white !important;
    border: 1px solid #5B5CE2;
    border-radius: 11px;
    min-height: 42px;
    font-weight: 700;
    transition: .2s ease;
}

.stButton > button p {
    color: white !important;
}

.stButton > button:hover {
    background: #4546C7;
    border-color: #4546C7;
    color: white !important;
    box-shadow: 0 5px 15px rgba(91,92,226,.18);
}

.stButton > button:disabled {
    background: #D8DCEF;
    border-color: #D8DCEF;
    color: #68758C !important;
}

.stTextInput input,
.stTextArea textarea {
    background: white !important;
    color: #172033 !important;
    border: 1px solid #DCE2ED !important;
    border-radius: 11px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #8A95A8 !important;
}

[data-baseweb="select"] > div {
    background: white !important;
    border-color: #DCE2ED !important;
    color: #172033 !important;
}

[data-testid="stFileUploader"] {
    background: #F8F9FF;
    border: 1px dashed #A9A9ED;
    border-radius: 14px;
    padding: 10px;
}

[data-testid="stFileUploader"] * {
    color: #27334A;
}

[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #E7EAF1;
    border-radius: 17px;
    padding: 17px;
    margin: 12px 0;
    box-shadow: 0 3px 12px rgba(25,36,58,.025);
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #263248 !important;
    line-height: 1.75;
}

[data-testid="stChatInput"] {
    background: white;
    border: 1px solid #DCE2ED;
    border-radius: 15px;
}

[data-testid="stChatInput"] textarea {
    color: #172033 !important;
}

[data-testid="stExpander"] {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {
    color: #263248 !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #19243A;
}

[data-testid="stMetricLabel"] {
    color: #65728A;
}

.stAlert {
    border-radius: 12px;
}

hr {
    border-color: #E5E9F2;
}

.small-muted {
    color: #68758C;
    font-size: 12px;
}

.source-box {
    background: #F5F6FF;
    border: 1px solid #E0E2FA;
    border-radius: 12px;
    padding: 13px;
    margin: 8px 0;
}

.source-box strong {
    color: #3034A0;
    font-size: 13px;
}

.source-box small {
    color: #65728A;
    font-size: 12px;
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

    def upload(self, uploaded_file):
        response = requests.post(
            f"{self.base_url}/documents/upload",
            files={
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type or "application/octet-stream"
                )
            },
            timeout=600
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
    "pending_question": None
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

    with st.expander("＋ Upload a document", expanded=False):

        uploaded_file = st.file_uploader(
            "Choose a PDF, Word, PowerPoint or Excel file",
            type=[
                "pdf", "docx", "pptx", "xlsx",
                "csv", "html", "htm", "md",
                "png", "jpg", "jpeg", "tiff", "bmp"
            ],
            key="rag_upload"
        )

        if st.button(
            "Upload and process",
            use_container_width=True,
            disabled=uploaded_file is None or not backend_online
        ):

            try:
                with st.spinner(
                    "Reading document, generating embeddings and indexing..."
                ):
                    result = api.upload(uploaded_file)

                st.success(
                    f"Successfully indexed {result['total_chunks']} chunks."
                )

                st.rerun()

            except requests.RequestException as error:
                st.error(get_error(error))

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
# CHAT INPUT
# ============================================================

question = st.chat_input(
    "Message RAG...",
    disabled=(
        not st.session_state.selected_documents
        or not backend_online
    )
)

if question is None:
    question = st.session_state.pending_question

st.session_state.pending_question = None


if question:

    current_document_ids = list(
        st.session_state.selected_documents
    )

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        try:

            with st.spinner(
                "Searching selected documents and preparing your answer..."
            ):

                result = api.chat(
                    question=question,
                    document_ids=current_document_ids,
                    top_k=5
                )

            answer = result.get(
                "answer",
                "No answer was generated."
            )

            sources = result.get("sources") or []

            st.markdown(answer)

            get_sources(sources)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })

        except requests.RequestException as error:

            message = get_error(error)

            st.error(message)

            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Request failed: {message}",
                "sources": []
            })

        except Exception as error:

            message = str(error)

            st.error(message)

            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Unexpected error: {message}",
                "sources": []
            })
