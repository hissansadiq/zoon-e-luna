"""Tiny HTML helpers for tests (stdlib only)."""
import json
from html.parser import HTMLParser


class Page(HTMLParser):
    def __init__(self, html: str):
        super().__init__(convert_charrefs=True)
        self.html = html
        self.links, self.imgs, self.metas, self.jsonld, self.scripts = [], [], [], [], []
        self.lang = None
        self.linkrels = []
        self._stack, self._buf, self.text_parts, self.main_parts = [], [], [], []
        self._in_main = 0
        self._ld = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "a":
            self.links.append(a)
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "link":
            self.linkrels.append(a)
        elif tag == "script":
            if a.get("type") == "application/ld+json":
                self._ld = []
            else:
                self.scripts.append(a)
        elif tag == "main":
            self._in_main += 1
        self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "script" and self._ld is not None:
            self.jsonld.append(json.loads("".join(self._ld)))
            self._ld = None
        if tag == "main":
            self._in_main -= 1
        if self._stack:
            self._stack.pop()

    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
            return
        if self._stack and self._stack[-1] in ("script", "style"):
            return
        self.text_parts.append(data)
        if self._in_main:
            self.main_parts.append(data)

    # -- queries
    @property
    def text(self):
        return " ".join(" ".join(self.text_parts).split())

    @property
    def main_text(self):
        return "\n".join(s.strip() for s in self.main_parts if s.strip())

    def meta(self, key):
        for m in self.metas:
            if m.get("property") == key or m.get("name") == key:
                return m.get("content")
        return None

    def hrefs(self):
        return [a.get("href") for a in self.links if a.get("href")]
