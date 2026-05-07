import os, json

def generate_source_config(name, base_url, description):
    api_key = os.getenv('ANTHROPIC_API_KEY', '')
    if not api_key:
        return _fallback(name, base_url)
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        prompt = f"""You are a web scraping expert. Return ONLY a JSON scraper config for:
Name: {name}
URL: {base_url}
Description: {description}

Return JSON with keys: list_selector, title_selector, content_selector,
author_selector, date_selector, pagination, keyword_search_url,
rate_limit_seconds, notes"""
        msg = client.messages.create(
            model='claude-opus-4-6', max_tokens=512,
            messages=[{'role': 'user', 'content': prompt}]
        )
        raw   = msg.content[0].text.strip()
        start = raw.find('{')
        end   = raw.rfind('}') + 1
        return json.loads(raw[start:end])
    except Exception as e:
        return _fallback(name, base_url, str(e))

def _fallback(name, base_url, error=''):
    return {
        'list_selector': 'div.post, article',
        'title_selector': 'h1, h2, .post-title',
        'content_selector': 'p, .post-body',
        'author_selector': '.author',
        'date_selector': 'time',
        'pagination': f'{base_url}?page={{n}}',
        'keyword_search_url': f'{base_url}/search?q={{keyword}}',
        'rate_limit_seconds': 2,
        'notes': f'Auto-generated template for {name}.' + (f' Error: {error}' if error else ''),
    }