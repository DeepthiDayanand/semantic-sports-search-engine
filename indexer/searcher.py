import sys
import urllib3
from elasticsearch import Elasticsearch

# Suppress insecure connection warnings for local development
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def run_search(query_text, limit=10):
    # Design Choice: verify_certs=False allows connection to local ES without SSL setup
    es = Elasticsearch(
        ["http://localhost:9200"],
        verify_certs=False, 
        ssl_show_warn=False
    )
    
    INDEX_NAME = "project_index"

    search_query = {
        "size": limit,  # Fixed: Moved size inside the body to avoid DeprecationWarning
        "query": {
            "multi_match": {
                "query": query_text,
                "fields": ["title^2", "content", "hashtags"],
                "fuzziness": "AUTO"
            }
        }
    }

    # Fixed: Passing only the body parameter
    response = es.search(index=INDEX_NAME, body=search_query)
    
    results = []
    for hit in response['hits']['hits']:
        results.append({
            "id": hit["_id"],
            "score": hit["_score"],
            "title": hit["_source"].get("title", "No Title"),
            "content": hit["_source"].get("content", "")[:200] + "...",
            "url": hit["_source"].get("url", "No URL")
        })
    return results

if __name__ == "__main__":
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        search_results = run_search(query)
        
        if not search_results:
            print("No results found.")
        else:
            for r in search_results:
                print(f"Score: [{r['score']:.2f}] | Title: {r['title']}")
                print(f"URL: {r['url']}\n" + "-"*30)
    else:
        print("Usage: python3 searcher.py <search_query>")