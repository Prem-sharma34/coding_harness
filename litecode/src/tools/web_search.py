import re
from html import unescape
from urllib.parse import parse_qs, unquote, urlparse

import requests

LIMIT = 5
TIMEOUT = 10
_TITLE = re.compile(
    r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',
    re.I | re.S,
)
_SNIPPET = re.compile(
    r'class="result__snippet"[^>]*>(.*?)</',
    re.I | re.S,
)


def _text(raw):
    return unescape(re.sub(r"<[^>]+>", "", raw)).strip()


def _url(href):
    href = unescape(href)
    query = parse_qs(urlparse(href).query)
    if "uddg" in query:
        return unquote(query["uddg"][0])
    return href


def _parse(html):
    titles = _TITLE.findall(html)
    snippets = [_text(s) for s in _SNIPPET.findall(html)]
    results = []
    for i, (href, title) in enumerate(titles):
        snippet = snippets[i] if i < len(snippets) else ""
        results.append((_text(title), _url(href), snippet))
        if len(results) >= LIMIT:
            break
    return results


def web_search(query):
    query = (query or "").strip()
    if not query:
        return "Error: query is required"

    try:
        response = requests.post(
            "https://html.duckduckgo.com/html/",
            data={"q": query},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        return f"Error: web search failed: {exc}"

    hits = _parse(response.text)
    if not hits:
        return "No results found"

    lines = []
    for i, (title, url, snippet) in enumerate(hits, 1):
        lines.append(f"{i}. {title}\n   {url}\n   {snippet}")
    return "\n".join(lines)
