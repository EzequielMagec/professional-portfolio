import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
import build_site

ROOT = Path(__file__).resolve().parents[1]

class Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.hrefs = []
        self.h1 = 0
        self.lang = None
        self.scripts = 0
        self.captions = 0

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if "id" in d:
            self.ids.append(d["id"])
        if tag in ("a", "link") and "href" in d:
            self.hrefs.append(d["href"])
        if tag == "h1":
            self.h1 += 1
        if tag == "html":
            self.lang = d.get("lang")
        if tag == "script":
            self.scripts += 1
        if tag == "caption":
            self.captions += 1

class PortfolioSiteTests(unittest.TestCase):
    def audit(self, name):
        s = (ROOT / "docs" / name).read_text(encoding="utf-8")
        p = Audit()
        p.feed(s)
        return s,p

    def test_generated_pages_are_current(self):
        for name,en in (("index.html",False),("en.html",True)):
            self.assertEqual(self.audit(name)[0],build_site.page(en))

    def test_language_parity(self):
        _,es=self.audit("index.html")
        _,en=self.audit("en.html")
        self.assertEqual((es.lang,en.lang),("es","en"))
        self.assertEqual(es.ids,en.ids)
        def evidence(p):
            return [u for u in p.hrefs if u.startswith(build_site.REPO+"/blob/main/")]
        self.assertEqual(evidence(es),evidence(en))

    def test_anchors_and_semantics(self):
        for name in ("index.html","en.html"):
            _,p=self.audit(name)
            self.assertEqual(len(p.ids),len(set(p.ids)))
            self.assertEqual(p.h1,1)
            self.assertEqual(p.scripts,0)
            self.assertEqual(p.captions,1)
            for u in p.hrefs:
                if u.startswith("#"):
                    self.assertIn(u[1:],p.ids)
                elif u.startswith(build_site.REPO+"/blob/main/"):
                    path=u.split("/blob/main/",1)[1]
                    self.assertTrue((ROOT/path).is_file(),path)
                elif not urlparse(u).scheme:
                    self.assertTrue((ROOT/"docs"/u).exists(),u)

    def test_no_private_repository_or_contact_details(self):
        for name in ("index.html","en.html"):
            s,page=self.audit(name)
            for url in page.hrefs:
                if urlparse(url).netloc == "github.com":
                    self.assertTrue(url == build_site.REPO or url.startswith(build_site.REPO + "/"))
            self.assertNotIn("mailto:",s)
            self.assertIn("135.00",s)

if __name__=="__main__":
    unittest.main()
