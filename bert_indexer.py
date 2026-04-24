import json
import time
import numpy as np
import argparse
import os
import re


os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from transformers import BertTokenizerFast
from sentence_transformers import SentenceTransformer


class BERTIndexer:

    def __init__(self, input_dir,
                 embedding_file="bert_embeddings.npy",
                 mapping_file="passage_mapping.json"):

        self.input_dir = input_dir
        self.embedding_file = embedding_file
        self.mapping_file = mapping_file

        self.tokenizer = BertTokenizerFast.from_pretrained("bert-base-uncased")
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

        self.max_tokens = 512
        self.stride = 128

        self.passages = []
        self.metadata = []


    def clean_content(self, text):

        text = text.replace("\n", " ")
        text = text.replace("\t", " ")
        text = re.sub(r"\s+", " ", text)

        return text.strip()


    def split_into_passages(self, text):

        tokens = self.tokenizer.encode(text, add_special_tokens=False)

        passages = []

        start = 0

        while start < len(tokens):

            end = start + self.max_tokens
            chunk = tokens[start:end]

            passage = self.tokenizer.decode(chunk)

            passages.append(passage)

            start += self.max_tokens - self.stride

        return passages


    def load_data(self):

        print("Loading dataset...")

        for filename in os.listdir(self.input_dir):

            if not filename.endswith(".json"):
                continue

            file_path = os.path.join(self.input_dir, filename)

            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            for doc_id, doc in data.items():

                content = self.clean_content(doc["content"])
                url = doc["url"]

                passages = self.split_into_passages(content)

                for p in passages:

                    self.passages.append(p)

                    self.metadata.append({
                        "doc_id": doc_id,
                        "url": url,
                        "passage": p
                    })

        print(f"Total passages: {len(self.passages)}")


    def generate_embeddings(self):

        print("Generating BERT embeddings...")

        start = time.time()

        embeddings = self.model.encode(
            self.passages,
            batch_size=64,
            show_progress_bar=True,
            convert_to_numpy=True
        )

        end = time.time()

        print(f"Embedding time: {end-start:.2f} seconds")

        return embeddings


    def save(self, embeddings):

        np.save(self.embedding_file, embeddings)

        with open(self.mapping_file, "w") as f:
            json.dump(self.metadata, f, indent=2)

        print("Saved embeddings:", self.embedding_file)
        print("Saved mapping:", self.mapping_file)


    def run(self):

        self.load_data()

        embeddings = self.generate_embeddings()

        self.save(embeddings)


def main(args):

    indexer = BERTIndexer(args.input_dir)

    indexer.run()


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("--input_dir", type=str, required=True)

    args = parser.parse_args()

    main(args)