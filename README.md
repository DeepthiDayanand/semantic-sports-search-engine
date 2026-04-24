# ArenaSense: Semantic Sports Search Engine

ArenaSense is an end-to-end sports information retrieval project that combines web crawling, passage-level indexing, transformer embeddings, and semantic search.

It includes two search workflows:
- BERT-based semantic retrieval over passage embeddings.
- Elasticsearch lexical retrieval with a custom analyzer.

## Why this project?

Traditional keyword search misses meaning when wording differs. ArenaSense uses sentence embeddings to find passages that are semantically similar to a query, even when exact words do not match.

## Key Features

- Domain-focused crawling pipeline for sports web pages.
- Passage chunking using BERT tokenizer constraints.
- Dense embedding generation with all-MiniLM-L6-v2.
- Fast top-k semantic retrieval using cosine similarity.
- Streamlit web app for interactive querying.
- Optional Elasticsearch index/search pipeline for lexical comparison.

## Project Structure

```text
project-root/
  app.py                  # Streamlit semantic search UI
  bert_indexer.py         # Builds passage embeddings + mapping
  bert_search.py          # CLI semantic search
  bert_embeddings.npy     # Generated locally (not tracked in Git)
  passage_mapping.json    # Generated locally (not tracked in Git)
  data/
    sports_output.json    # Generated locally (not tracked in Git)
  indexer/
    spider.py             # Core crawler logic
    crawler.py            # Crawl entrypoint
    crawler.sh            # Crawl shell wrapper
    indexbuilder.py       # Elasticsearch indexing
    indexbuilder.sh       # ES indexing shell wrapper
    searcher.py           # Elasticsearch search CLI
```

## Tech Stack

- Python 3.9+
- Sentence Transformers
- Hugging Face Transformers
- NumPy
- Streamlit
- Elasticsearch (optional path)

## Setup

### Important: Large Files Are Not Committed

GitHub rejects files larger than 100 MB. The following generated artifacts are intentionally excluded from version control:
- bert_embeddings.npy
- passage_mapping.json
- data/sports_output.json

Generate them locally using the steps in Workflow A and Workflow B.

### 1. Create environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install numpy streamlit sentence-transformers transformers elasticsearch urllib3
```

## Workflow A: BERT Semantic Search

### Step 1. Build passage embeddings

```bash
python3 bert_indexer.py --input_dir data
```

This generates local files (not committed to Git):
- bert_embeddings.npy
- passage_mapping.json

### Step 2. Run CLI semantic search

```bash
python3 bert_search.py
```

### Step 3. Run Streamlit app

```bash
streamlit run app.py
```

Then open the local URL shown in terminal and search with natural language queries such as:
- best football comebacks
- olympic sprint history
- how basketball defense evolved

## Workflow B: Crawl + Elasticsearch (Optional)

### Step 1. Crawl sports pages

```bash
cd indexer
bash crawler.sh seed.txt 2 120 sports_test.json
```

To recreate the main dataset used by the BERT pipeline, write crawler output to:

```bash
bash crawler.sh seed.txt 2 120 ../data/sports_output.json
```

Arguments are:
- seed file path
- max crawl depth
- crawl time limit (seconds)
- output JSON file

### Step 2. Build Elasticsearch index

```bash
bash indexbuilder.sh . standard
```

### Step 3. Query Elasticsearch index

```bash
python3 searcher.py "Cristiano Ronaldo goals"
```

## Data Expectations

For BERT indexing, each JSON document should contain:
- content: text body
- url: source URL

The indexer cleans text, chunks it into token windows, and stores passage-level metadata.

## Notes

- If you are on macOS and see OpenMP duplicate library warnings, the project already sets KMP_DUPLICATE_LIB_OK.
- Large corpora may take time to encode; batch size is set to improve throughput.
- Embedding quality can be improved further with domain-specific fine-tuning.
- If a push is rejected with GH001 large-file errors, remove the file from Git history or track it with Git LFS.

## Future Improvements

- Add evaluation metrics (MRR, Recall@k, nDCG).
- Add reranking with cross-encoders.
- Support filtering by sport, year, or source.
- Add automated tests for indexing and retrieval modules.

## License

Add a license file if you plan to publish or distribute this project.
