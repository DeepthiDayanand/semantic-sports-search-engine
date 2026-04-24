import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import streamlit as st
import numpy as np
import json
from sentence_transformers import SentenceTransformer

st.set_page_config(page_title="Sports Wiki Search Engine", layout="wide")

@st.cache_resource
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")

@st.cache_data
def load_data():
    embeddings = np.load("bert_embeddings.npy")
    with open("passage_mapping.json") as f:
        passages = json.load(f)
    return embeddings, passages

model = load_model()
embeddings, passages = load_data()

st.title("🏀 ArenaSense - A Sports Wiki Search Engine")
st.write("Semantic search using BERT embeddings")

query = st.text_input("Enter your query")

top_k = st.slider("Number of results", 1, 10, 5)

def search(query, k):

    query_embedding = model.encode(query)

    norms = np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query_embedding)

    scores = np.dot(embeddings, query_embedding) / norms

    top_indices = np.argsort(scores)[-k:][::-1]

    results = []

    for idx in top_indices:
        results.append(passages[idx])

    return results


if query:

    results = search(query, top_k)

    st.subheader("Results")

    for r in results:

        st.markdown(f"### {r['url']}")
        st.write(r["passage"][:400] + "...")
        st.divider()