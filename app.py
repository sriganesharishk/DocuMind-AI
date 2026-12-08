import streamlit as st
import pymupdf
import hashlib

from vector_store import (
    create_chunks,
    create_index,
    search_documents
)

from ai_engine import (
    generate_answer,
    summarize_document
)

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)
st.markdown("""
<style>

[data-testid="stMetric"] {
    background-color: #1E293B;
    border: 1px solid #334155;
    padding: 20px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    color: #60A5FA;
    font-weight: bold;
}

.stButton > button {
    background-color: #2563EB;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #1D4ED8;
    color: white;
}

.stDownloadButton > button {
    border: 1px solid #3B82F6;
    border-radius: 8px;
}

[data-testid="stSidebar"] {
    border-right: 1px solid #334155;
}

</style>
""", unsafe_allow_html=True)


st.title("📚 DocuMind AI")
st.subheader("Intelligent Document Search and Summarization")

st.write("Upload a PDF, ask questions and generate summaries.")

with st.sidebar:

    st.title("📚 DocuMind AI")
    st.caption("Your Intelligent Document Assistant")

    st.divider()

    st.subheader("📁 Document Workspace")

    uploaded_file = st.file_uploader(
        "Upload your PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:
        st.success("Document uploaded")
        st.write(uploaded_file.name)

    st.divider()

    st.subheader("⚙️ Technologies")

    st.markdown("""
    - Python
    - Streamlit
    - Sentence Transformers
    - FAISS
    - Gemini AI
    - RAG Architecture
    """)

    st.divider()

    st.caption("DocuMind AI | Version 1.0")



def process_pdf(file_bytes):

    text = ""
    chunks = []
    page_numbers = []

    with pymupdf.open(
        stream=file_bytes,
        filetype="pdf"
    ) as document:

        total_pages = len(document)

        for page_number, page in enumerate(document, start=1):

            page_text = page.get_text()
            text += page_text + "\n"

            page_chunks = create_chunks(page_text)

            chunks.extend(page_chunks)
            page_numbers.extend(
                [page_number] * len(page_chunks)
            )

    index = create_index(chunks) if chunks else None

    return text, total_pages, chunks, page_numbers, index


if uploaded_file is not None:

    try:

        file_bytes = uploaded_file.getvalue()
        file_id = hashlib.sha256(file_bytes).hexdigest()

        if st.session_state.get("file_id") != file_id:

            with st.spinner("Processing document using AI..."):

                st.session_state["processed_pdf"] = (
                    process_pdf(file_bytes)
                )

            st.session_state["file_id"] = file_id
            st.session_state["summary"] = ""
            st.session_state["answer"] = ""
            st.session_state["results"] = []

        text, total_pages, chunks, page_numbers, index = (
            st.session_state["processed_pdf"]
        )

        if index is None:
            st.warning("No readable text found.")
            st.stop()

        st.success("Document processed successfully!")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Pages", total_pages)
        col2.metric("Text Chunks", len(chunks))
        col3.metric("Total Words", len(text.split()))

        with st.expander("View Extracted Text"):

            st.text_area(
                "Document Content",
                text,
                height=250,
                disabled=True
            )

        st.divider()

        allow_ai = st.checkbox(
            "Allow sending document content to Gemini AI",
            key=f"permission_{file_id}"
        )

        st.caption(
            "Enable this only for public or non-confidential documents."
        )

        tab1, tab2 = st.tabs([
            "🔍 Ask Questions",
            "📝 Generate Summary"
        ])

        with tab1:

            st.header("AI Document Assistant")

            question = st.text_input(
                "Ask a question about your document",
                placeholder="Enter your question..."
            )

            if st.button("Ask Question"):

                st.session_state["answer"] = ""
                st.session_state["results"] = []

                if not question.strip():

                    st.warning("Please enter a question.")

                else:

                    with st.spinner("Searching document..."):

                        results = search_documents(
                            question,
                            index,
                            chunks,
                            top_k=3
                        )

                    st.session_state["results"] = results

                    context = "\n\n".join(
                        result["text"] for result in results
                    )

                    if allow_ai:

                        try:

                            with st.spinner("Generating AI answer..."):

                                st.session_state["answer"] = (
                                    generate_answer(question, context)
                                    or ""
                                )

                        except Exception:

                            st.warning(
                                "Gemini is unavailable. "
                                "Local search results are still available."
                            )

            if allow_ai and st.session_state.get("answer"):

                st.subheader("🤖 AI Generated Answer")
                st.write(st.session_state["answer"])

            if st.session_state.get("results"):

                st.subheader("📖 Source References")

                for i, result in enumerate(
                    st.session_state["results"],
                    start=1
                ):

                    matching_pages = sorted({
                        page_numbers[j]
                        for j, chunk in enumerate(chunks)
                        if chunk == result["text"]
                    })

                    with st.expander(f"Source {i}"):

                        st.write(result["text"])

                        st.caption(
                            f"Similarity: {result['score']:.4f}"
                        )

                        st.caption(
                            f"File: {uploaded_file.name} | "
                            f"Pages: {matching_pages}"
                        )

        with tab2:

            st.header("📝 AI Document Summary")

            st.write(
                "Generate a summary with important concepts "
                "and key points."
            )

            if st.button(
                "Generate Summary",
                disabled=not allow_ai
            ):

                st.session_state["summary"] = ""

                try:

                    with st.spinner("Summarizing document..."):

                        st.session_state["summary"] = (
                            summarize_document(text) or ""
                        )

                    if not st.session_state["summary"]:
                        st.warning("No summary received.")

                except Exception as error:
                    status = getattr(error, "code", None)

                    if status == 429:
                        st.warning("Gemini API usage limit reached.")

                    elif status == 503:
                        st.warning("Gemini server is temporarily busy.")

                    else:
                        st.error(f"Summary failed: {type(error).__name__}")

                    if status:
                        st.caption(f"API error code: {status}")



            if not allow_ai:

                st.info(
                    "Enable the Gemini permission checkbox "
                    "to generate a summary."
                )

            if allow_ai and st.session_state.get("summary"):

                st.success("Summary generated successfully!")

                st.markdown(st.session_state["summary"])

                st.download_button(
                    label="Download Summary",
                    data=st.session_state["summary"],
                    file_name="DocuMind_Summary.txt",
                    mime="text/plain"
                )

    except Exception as error:

        st.error(f"Error: {error}")

else:

    for key in [
        "file_id",
        "processed_pdf",
        "summary",
        "answer",
        "results"
    ]:
        st.session_state.pop(key, None)
