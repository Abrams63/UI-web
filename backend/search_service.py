import os
import re
from typing import List, Dict, Optional
from pathlib import Path
from bs4 import BeautifulSoup

class SearchService:
    def __init__(self, search_dir: str = "..", search_extensions: List[str] = None):
        self.search_dir = search_dir
        self.search_extensions = search_extensions or ['html', 'htm']
        self.side_chars = 15

    def list_files(self, directory: str) -> List[str]:
        """List all files in the directory with specified extensions"""
        files = []
        for root, dirs, filenames in os.walk(directory):
            for filename in filenames:
                if any(filename.lower().endswith(ext) for ext in self.search_extensions):
                    files.append(os.path.join(root, filename))
        return files

    def get_page_title(self, content: str) -> str:
        """Extract page title from HTML content"""
        soup = BeautifulSoup(content, 'html.parser')
        title_tag = soup.find('title')
        return title_tag.get_text() if title_tag else ""

    def extract_body_content(self, content: str) -> str:
        """Extract content only between <body></body> tags"""
        soup = BeautifulSoup(content, 'html.parser')
        body_tag = soup.find('body')
        if body_tag:
            clean_content = body_tag.get_text()
            # Remove duplicate whitespaces, carriage returns, tabs, etc
            clean_content = re.sub(r'\s+', ' ', clean_content)
            return clean_content
        return ""

    def search_in_file(self, file_path: str, search_term: str) -> List[Dict]:
        """Search for term in a specific file"""
        results = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                content = f.read()
        
        page_title = self.get_page_title(content)
        clean_content = self.extract_body_content(content)
        
        # Find all occurrences of search term (case-insensitive)
        matches = []
        search_term_lower = search_term.lower()
        content_lower = clean_content.lower()
        
        start = 0
        while True:
            pos = content_lower.find(search_term_lower, start)
            if pos == -1:
                break
            matches.append(pos)
            start = pos + 1
        
        # Create result snippets around each match
        for pos in matches:
            side_chars = self.side_chars if pos >= self.side_chars else pos
            pos_end = side_chars * 9 + len(search_term)
            
            pos_start = pos - side_chars
            snippet = clean_content[pos_start:pos_start + pos_end]
            
            # Highlight the search term
            highlighted_snippet = re.sub(
                f'({re.escape(search_term)})', 
                r'<span class="search">\1</span>', 
                snippet, 
                flags=re.IGNORECASE
            )
            
            results.append({
                'file_path': file_path,
                'page_title': page_title,
                'snippet': highlighted_snippet,
                'position': pos
            })
        
        return results

    def search(self, search_term: str, filter_pattern: Optional[str] = None) -> List[Dict]:
        """Main search function"""
        if not search_term:
            return []
        
        # Get all files to search
        files = self.list_files(self.search_dir)
        
        # Apply filter if provided
        if filter_pattern:
            import fnmatch
            files = [f for f in files if fnmatch.fnmatch(f, filter_pattern)]
        
        all_results = []
        
        for file_path in files:
            if os.path.getsize(file_path) == 0:
                continue
            
            results = self.search_in_file(file_path, search_term)
            all_results.extend(results)
        
        # Sort results by relevance (for now, just by file path)
        all_results.sort(key=lambda x: x['file_path'])
        
        return all_results