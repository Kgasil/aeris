"""Static regression checks for the unpublished institutional preview."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


ROOT = Path(__file__).parent / 'institutional'


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.elements = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


def check_site():
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    page = Page(html)
    ids = [attrs['id'] for _, attrs in page.elements if 'id' in attrs]
    assert len(ids) == len(set(ids)), 'Duplicate HTML IDs'
    assert sum(tag == 'h1' for tag, _ in page.elements) == 1
    assert sum(tag == 'main' for tag, _ in page.elements) == 1
    compatibility_anchors = {
        'principal', 'inicio', 'produto', 'ferramentas', 'principios', 'instalacao',
        'aeris-ai-setup', 'desktop-history', 'roadmap',
    }
    assert compatibility_anchors <= set(ids), compatibility_anchors - set(ids)
    for tag, attrs in page.elements:
        assert not any(k.startswith('on') or k == 'style' for k in attrs), (tag, attrs)
        for id_attr in ('aria-labelledby', 'aria-describedby', 'for'):
            assert all(ref in ids for ref in attrs.get(id_attr, '').split()), (tag, attrs)
        if tag == 'a':
            href = attrs['href']
            assert (href.startswith('#') and href[1:] in ids) or urlsplit(href).scheme == 'https', href
            if attrs.get('target') == '_blank':
                assert {'noopener', 'noreferrer'} <= set(attrs.get('rel', '').split())
        for path in (attrs.get('src'), attrs.get('href') if tag == 'link' else None):
            if path is not None:
                assert not urlsplit(path).netloc and not urlsplit(path).scheme
                assert (ROOT / path).resolve().is_relative_to(ROOT.resolve())
                assert (ROOT / path).is_file(), path
    assets = (ROOT / 'content.js').read_text(encoding='utf-8')
    assert not re.search(r'workers\.dev|cloudflareaccess\.com', html + assets, re.I), 'Private service address in public preview'
    translations = json.loads(assets.split('const AERIS_COPY =', 1)[1].strip().removesuffix(';'))
    keys = {attrs[key] for _, attrs in page.elements for key in ('data-t', 'data-a') if key in attrs}
    assert {'es', 'en', 'pt-BR'} == set(translations)
    for language, copy in translations.items():
        required = keys | {'title', 'feedbackEmpty', 'feedbackReady', 'feedbackCopied', 'feedbackCopyFailed'}
        if language == 'pt-BR':
            required -= keys | {'title'}
        assert required <= copy.keys(), (language, required - copy.keys())
        assert all(isinstance(value, str) and value.strip() for value in copy.values())
    csp, = (attrs['content'] for tag, attrs in page.elements if tag == 'meta'
            and attrs.get('http-equiv', '').lower() == 'content-security-policy')
    assert {"default-src 'none'", "connect-src 'none'", "form-action 'none'"} <= {
        directive.strip() for directive in csp.split(';')}
    script = (ROOT / 'site.js').read_text(encoding='utf-8')
    assert not re.search(r'\b(fetch|XMLHttpRequest|WebSocket|localStorage|sessionStorage|innerHTML)\b', script)
    assert 'event.preventDefault()' in script
    assert 'previewText.textContent = draftText()' in script
    css = (ROOT / 'site.css').read_text(encoding='utf-8')
    assert not re.search(r'@import|url\s*\(', css, re.I)
    print(f'Preview OK: {len(ids)} IDs, {len(keys)} interface strings, 3 languages, local assets and CSP.')


if __name__ == '__main__':
    check_site()
