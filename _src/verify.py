"""Verify the generated multilingual site locally, without network access."""
from collections import Counter
import json
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from xml.etree import ElementTree

from bs4 import BeautifulSoup
from bibliografia import BOOKS, STUDIES, RESOURCES

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://jennerfeijoo.github.io/allkuyachana/'
FOLDERS = {'es': '', 'en': 'en/', 'da': 'da/'}


def data(filename):
    js = (ROOT / filename).read_text(encoding='utf-8')
    return json.loads(js.partition('=')[2].strip().removesuffix(';'))


def verify():
    pages = {file.name for file in ROOT.glob('*.html')}
    assert 'index.html' in pages
    anchors, links, sitemap = {}, [], set()
    ref_ids = set(BOOKS) | set(STUDIES) | set(RESOURCES)
    breeds = {'r' + str(row[1]) for row in json.loads(
        (ROOT / '_src/razas.json').read_text(encoding='utf-8'))}
    for lang, folder in FOLDERS.items():
        assert pages == {file.name for file in (ROOT / folder).glob('*.html')}, lang
        for filename in sorted(pages):
            path = folder + filename
            html = BeautifulSoup((ROOT / path).read_text(encoding='utf-8'), 'html.parser')
            assert html.html['lang'] == lang and html.title.get_text(strip=True), path
            ids = Counter(tag['id'] for tag in html.select('[id]'))
            assert all(n == 1 for n in ids.values()), (path, ids.most_common(1))
            anchors[path] = set(ids)
            if filename == 'fuentes.html':
                assert ref_ids <= anchors[path], (path, ref_ids - anchors[path])
            if filename == 'razas.html':
                assert breeds == {x['id'] for x in html.select('.breed-list details')}, path
            suffix = '' if filename == 'index.html' else filename
            urls = {key: BASE + prefix + suffix for key, prefix in FOLDERS.items()}
            assert html.select_one('link[rel=canonical]')['href'] == urls[lang], path
            assert {a['hreflang']: a['href'] for a in html.select('link[hreflang]')} == {
                **urls, 'x-default': urls['es']}, path
            assert {a['lang']: urljoin(BASE + path, a['href']) for a in html.select('.language a')} == {
                key: BASE + prefix + filename for key, prefix in FOLDERS.items()}, path
            if filename != 'guardados.html':
                sitemap.add(urls[lang])
            for el in html.select('[href],[src]'):
                links.append((path, el.get('href') or el.get('src')))
        index = data(folder + 'indice.js' if folder else 'assets/indice.js')
        links.extend((folder + 'index.html', row[1]) for row in index)
        quiz = data(folder + 'quiz-questions.js')
        sizes = list(map(len, quiz))
        if not folder:
            expected_sizes = sizes
            expected_targets = Counter(row[1] for row in index)
        assert sizes == expected_sizes and Counter(row[1] for row in index) == expected_targets, lang
        for level in quiz:
            for question in level:
                assert len(set(question)) == 5 and all(question), (lang, question)

    assert sitemap == {tag.text for tag in ElementTree.parse(ROOT / 'sitemap.xml').iterfind('.//{*}loc')}
    checked = 0
    for origin, link in links:
        assert link, origin
        url = urljoin(BASE + origin, link)
        if not url.startswith(BASE):
            continue
        dest = urlsplit(url[len(BASE):])
        path = unquote(dest.path)
        if not path or path.endswith('/'):
            path += 'index.html'
        assert (ROOT / path).is_file(), (origin, link)
        if dest.fragment and path.endswith('.html'):
            assert unquote(dest.fragment) in anchors[path], (origin, link)
        checked += 1
    print(f'{len(anchors)} páginas y {checked} enlaces internos comprobados.')
    print(f'Por idioma, {len(index)} entradas, {len(breeds)} razas, {sum(sizes)} preguntas y {len(ref_ids)} referencias.')


if __name__ == '__main__':
    verify()
