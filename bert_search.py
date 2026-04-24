import numpy as np
import json
from sentence_transformers import SentenceTransformer
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

class BERTSearch:

    def __init__(self):

        self.embeddings = np.load("bert_embeddings.npy")

        with open("passage_mapping.json") as f:
            self.passages = json.load(f)

        self.model = SentenceTransformer("all-MiniLM-L6-v2")


    def cosine_similarity(self, a, b):

        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


    def search(self, query, k=5):

        query_embedding = self.model.encode(query)

        scores = []

        for i, emb in enumerate(self.embeddings):

            sim = self.cosine_similarity(query_embedding, emb)

            scores.append((sim, i))

        scores.sort(reverse=True)

        results = []

        for score, idx in scores[:k]:

            results.append(self.passages[idx])

        return results


if __name__ == "__main__":

    searcher = BERTSearch()

    while True:

        query = input("\nQuery: ")

        results = searcher.search(query)

        for r in results:

            print("\nURL:", r["url"])
            print("Snippet:", r["passage"][:200])