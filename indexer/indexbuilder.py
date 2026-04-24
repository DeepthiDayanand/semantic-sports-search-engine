import os
import json
import hashlib
import argparse
from elasticsearch import Elasticsearch
from elasticsearch.helpers import parallel_bulk

def generate_id(content):
    """Generates a unique ID based on content to prevent duplicates."""
    return hashlib.md5(content.encode('utf-8')).hexdigest()

def create_index(es, index_name, analyzer_type):
    """Defines the index mapping and design choices."""
    # Design Choice: Removing stop words and using stemming to improve recall
    # We use 'keyword' type for hashtags to allow exact filtering.
    settings = {
        "settings": {
            "analysis": {
                "analyzer": {
                    "custom_analyzer": {
                        "type": "custom",
                        "tokenizer": "standard",
                        "filter": ["lowercase", "stop", "snowball"]
                    }
                }
            }
        },
        "mappings": {
            "properties": {
                "title": {"type": "text", "analyzer": "custom_analyzer"},
                "content": {"type": "text", "analyzer": "custom_analyzer"},
                "hashtags": {"type": "keyword"},
                "url": {"type": "keyword"}
            }
        }
    }
    
    if es.indices.exists(index=index_name):
        es.indices.delete(index=index_name)
    es.indices.create(index=index_name, body=settings)

def doc_generator(input_path, index_name):
    # Check if the path provided is a directory or a single file
    if os.path.isdir(input_path):
        files = [os.path.join(input_path, f) for f in os.listdir(input_path) if f.endswith('.json')]
    else:
        files = [input_path]

    for file_path in files:
        print(f"Processing file: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                # items = data if isinstance(data, list) else [data] 
                items = data.values() if isinstance(data, dict) else data
                
                
                for item in items:
                    # Design Choice: We prioritize 'text' but fall back to other common keys
                    text_content = item.get("text") or item.get("content") or item.get("body") or ""
                    if not text_content:
                        continue
                        
                    yield {
                        "_index": index_name,
                        "_id": generate_id(text_content), # Prevents duplicates
                        "_source": {
                            "title": item.get("title", "No Title"),
                            "content": text_content,
                            "url": item.get("url", "")
                        }
                    }
            except Exception as e:
                print(f"Could not read {file_path}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", required=True, help="Input directory")
    parser.add_argument("--analyzer", default="standard", help="Analyzer options")
    args = parser.parse_args()

    es = Elasticsearch(["http://localhost:9200"])
    INDEX_NAME = "project_index"

    print(f"Building index with analyzer: {args.analyzer}...")
    create_index(es, INDEX_NAME, args.analyzer)

    # Multi-threaded indexing for high throughput
    successes = 0
    for ok, action in parallel_bulk(es, doc_generator(args.dir, INDEX_NAME), thread_count=4):
        if ok: successes += 1
    
    print(f"Successfully indexed {successes} documents.")