import hashlib
import json
import requests
import time
import os
from bs4 import BeautifulSoup
from collections import deque
from urllib.parse import urlparse, urlunparse, urljoin
from tqdm import tqdm

class WebCrawler:
    def __init__(self, seed_urls, max_depth=2, time_limit=1800, visited_file="../visited_urls.json", output_file="./data/sports.json"):
        self.existing_visited = self.load_json(visited_file)
        self.current_session_visited = set() 
        self.scraped_data = self.load_json(output_file)
        self.url_queue = deque([(url, 0) for url in seed_urls]) 
        self.visited_file = visited_file
        self.output_file = output_file
        self.max_depth = max_depth
        self.time_limit = time_limit
        self.start_time = time.time()

    @staticmethod
    def load_json(file):
        try:
            with open(file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_json(self, data, file):
        with open(file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    @staticmethod
    def generate_url_hash(url):
        return hashlib.sha256(url.encode('utf-8')).hexdigest()

    @staticmethod
    def normalize_url(url):
        parsed_url = urlparse(url)
        return urlunparse(parsed_url._replace(fragment='', query=''))

    @staticmethod
    def extract_text_content(soup):
        content_parts = []
        for header in soup.find_all(['h1', 'h2', 'h3']):
            content_parts.append(header.get_text(strip=True))
        for para in soup.find_all('p'):
            content_parts.append(para.get_text(strip=True))
        for li in soup.find_all('li'):
            content_parts.append(li.get_text(strip=True))
        return "\n".join(content_parts)

    @staticmethod
    def extract_links(soup, base_url):
        links = set()
        allowed_domains = ['nfl.fandom.com', 'basketball.fandom.com', 'americanfootball.fandom.com']
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_url = urljoin(base_url, href)
            if any(domain in full_url for domain in allowed_domains) and '/wiki/' in full_url:
                exclude_list = ['Special:', 'File:', 'Talk:', 'Action=', 'Category:', 'User:', 'auth.fandom.com']
                if not any(x in full_url for x in exclude_list):
                    links.add(full_url)
        return links

    def crawl(self, url, depth):
        normalized_url = self.normalize_url(url)
        url_hash = self.generate_url_hash(normalized_url)

        if url_hash in self.existing_visited or url_hash in self.current_session_visited:
            return False

        try:
            response = requests.get(normalized_url, timeout=10, allow_redirects=True)
            response.raise_for_status()
            
            final_url = self.normalize_url(response.url)
            final_hash = self.generate_url_hash(final_url)
            if final_hash in self.existing_visited or final_hash in self.current_session_visited:
                return False
            
            soup = BeautifulSoup(response.content, 'html.parser')
            text_content = self.extract_text_content(soup)
            
            self.current_session_visited.add(final_hash)  
            self.scraped_data[final_hash] = {
                "url": final_url,
                "content": text_content
            }

            if depth < self.max_depth:
                new_links = self.extract_links(soup, final_url)
                for new_url in new_links:
                    norm_new = self.normalize_url(new_url)
                    if self.generate_url_hash(norm_new) not in self.existing_visited:
                        self.url_queue.append((norm_new, depth + 1))
            return True
        except:
            return False

    def start_crawl(self):
        pbar = tqdm(unit="pages", desc="SportsWiki Crawler")
        
        try:
            while self.url_queue:
                if time.time() - self.start_time > self.time_limit:
                    pbar.write("Stopping: Time limit reached.")
                    break
                
                current_url, current_depth = self.url_queue.popleft()
                
                # Removed "size" from the postfix display here
                pbar.set_postfix({
                    "queue": len(self.url_queue), 
                    "depth": current_depth
                })
                
                if self.crawl(current_url, current_depth):
                    pbar.update(1)

                if len(self.current_session_visited) % 100 == 0:
                    self.save_json(self.scraped_data, self.output_file)

        finally:
            pbar.close()
            new_visited = {h: self.scraped_data[h]["url"] for h in self.current_session_visited if h in self.scraped_data}
            self.existing_visited.update(new_visited)
            self.save_json(self.existing_visited, self.visited_file)
            self.save_json(self.scraped_data, self.output_file)
            print(f"\nFinal session stats: {len(self.current_session_visited)} pages crawled.")