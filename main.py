import os

import streamlit as st
from dotenv import load_dotenv

from llama_index.llms.openai import OpenAI
from llama_index.embeddings.openai import OpenAIEmbedding
import wikipediaapi
from llama_index.core import Document
from llama_index.core import VectorStoreIndex, StorageContext, load_index_from_storage

load_dotenv()

os.getenv("OPENAI_API_KEY")

INDEX_DIR = "wiki_rag"
PAGES = [
    "Labrador Retriever",
    "Golden Retriever",
    "Afghan Hound",
    "Australian Cattle Dog",
    "Beagle",
    "Border Collie",
    "Chihuahua",
    "Dachshund",
    "Dobermann",
    "German Shepherd",
    "Indian pariah dog",
    "Siberian Husky",
]


@st.cache_resource
def get_index():
    if os.path.isdir(INDEX_DIR):
        storage = StorageContext.from_defaults(persist_dir=INDEX_DIR)
        return load_index_from_storage(storage)

    wiki = wikipediaapi.Wikipedia(
        language="en", user_agent="DogLoveRAG/1.0 (your_email@example.com)"
    )

    docs = []

    for title in PAGES:
        page = wiki.page(title)
        if page.exists():
            docs.append(Document(text=page.text, metadata={"title": title}))
    embedding_model = OpenAIEmbedding(model="text-embedding-3-small")
    index = VectorStoreIndex.from_documents(docs, embed_model=embedding_model)
    index.storage_context.persist(persist_dir=INDEX_DIR)

    return index


@st.cache_resource
def get_query_engine():
    index = get_index()

    llm = OpenAI(model="gpt-4o-mini", temperature=0.6)

    return index.as_query_engine(llm=llm, similarity_top_k=3)


def main():
    st.title("Dog Love")

    question = st.text_input("Ask a Question About Dogs")

    if st.button("Submit") and question:
        with st.spinner("Thinking..."):
            qa = get_query_engine()
            response = qa.query(question)

        st.subheader("Answer")
        st.write(response.response)

        st.subheader("Retrieved context")

        for src in response.source_nodes:
            st.markdown(src.node.get_content())


if __name__ == "__main__":
    main()
