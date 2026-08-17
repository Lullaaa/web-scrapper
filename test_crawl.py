import unittest
from crawl import normalize_url, get_heading_from_html, get_first_paragraph_from_html, get_urls_from_html, get_images_from_html, extract_page_data

class TestCrawl(unittest.TestCase):
    # Core assignment cases
    def test_normalize_url_https(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_slash(self):
        input_url = "https://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_http(self):
        input_url = "http://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_http_slash(self):
        input_url = "http://www.boot.dev/blog/path/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    # Key Edge Cases
    def test_normalize_url_root_only(self):
        # Bare domain with trailing slash vs no path
        input_url = "https://www.boot.dev/"
        actual = normalize_url(input_url)
        expected = "www.boot.dev"
        self.assertEqual(actual, expected)

    def test_normalize_url_no_subdomain(self):
        # Without 'www.'
        input_url = "https://boot.dev/path"
        actual = normalize_url(input_url)
        expected = "boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_capitalization(self):
        # Hostnames are case-insensitive in URLs
        input_url = "https://WWW.BOOT.DEV/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_strip_query_and_fragment(self):
        # Crawlers should identify pages regardless of URL params/anchors
        input_url = "https://www.boot.dev/blog/path?sort=asc#heading-1"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)
    
    #----TESTS FOR get_heading_from_html function------
    #Basic h1 extraction
    def test_get_heading_from_html_basic(self):
        input_body = "<html><body><h1>Test Title</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    # Fallback to h2 when h1 is missing
    def test_get_heading_fallback_to_h2(self):
        input_body = "<html><body><h2>Subtitle Heading</h2></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Subtitle Heading"
        self.assertEqual(actual, expected)

    # h1 takes precedence over h2 when both are present
    def test_get_heading_h1_precedence_over_h2(self):
        input_body = "<html><body><h2>Secondary</h2><h1>Primary</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "Primary"
        self.assertEqual(actual, expected)

    # First h1 if multiple h1s exist
    def test_get_heading_multiple_h1(self):
        input_body = "<html><body><h1>First</h1><h1>Second</h1></body></html>"
        actual = get_heading_from_html(input_body)
        expected = "First"
        self.assertEqual(actual, expected)

    # Returns empty string when neither h1 nor h2 exists
    def test_get_heading_no_headings(self):
        input_body = "<html><body><p>Just a paragraph</p></body></html>"
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    # Empty HTML or broken string
    def test_get_heading_empty_html(self):
        input_body = ""
        actual = get_heading_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    # Strips extra whitespace / handles nested child tags inside heading
    def test_get_heading_nested_tags_and_whitespace(self):
        input_body = "<html><body><h1>  Title with <span>nested</span> span  </h1></body></html>"
        actual = get_heading_from_html(input_body).strip()
        expected = "Title with nested span"
        self.assertEqual(actual, expected)

    #------TESTS BELOW FOR THE get_first_paragraph_from_html FUNCTION ----
    # 1. Main tag priority over outside paragraphs
    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = """<html><body>
            <p>Outside paragraph.</p>
            <main>
                <p>Main paragraph.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    # 2. Fallback to first p tag when no <main> tag exists
    def test_get_first_paragraph_fallback_no_main(self):
        input_body = """<html><body>
            <p>First paragraph.</p>
            <p>Second paragraph.</p>
        </body></html>""" 
        actual = get_first_paragraph_from_html(input_body)
        expected = "First paragraph."
        self.assertEqual(actual, expected)

    # 3. <main> tag exists, but has no <p> tag inside (fallback to outside p)
    def test_get_first_paragraph_empty_main_fallback_to_body_p(self):
        input_body = """<html><body>
            <main>
                <div>No paragraphs in main</div>
            </main>
            <p>Fallback paragraph outside main.</p>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Fallback paragraph outside main."
        self.assertEqual(actual, expected)

    # 4. Multiple <p> tags inside <main> (should return the first one)
    def test_get_first_paragraph_multiple_in_main(self):
        input_body = """<html><body>
            <main>
                <p>First in main.</p>
                <p>Second in main.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "First in main."
        self.assertEqual(actual, expected)

    # 5. Returns empty string when no <p> tag exists anywhere
    def test_get_first_paragraph_no_paragraphs(self):
        input_body = """<html><body>
            <main>
                <h1>Just a title</h1>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    # 6. Returns empty string for empty HTML
    def test_get_first_paragraph_empty_html(self):
        input_body = ""
        actual = get_first_paragraph_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    # 7. Nested inline tags inside <p> with whitespace cleaning
    def test_get_first_paragraph_nested_tags(self):
        input_body = """<html><body>
            <main>
                <p>Learn to code with <strong>real</strong> projects and <span>guidance</span>.</p>
            </main>
        </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Learn to code with real projects and guidance."
        self.assertEqual(actual, expected)



    #---- TESTS BELOW FOR THE get_urls_from_html FUNCTION ----
    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="https://crawler-test.com/path">Boot.dev</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/path"]
        self.assertEqual(actual, expected)

    # 2. Relative URL link resolved with base_url
    def test_get_urls_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a href="/blog/news">News</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/blog/news"]
        self.assertEqual(actual, expected)

    # 3. Multiple links (mixture of relative and absolute)
    def test_get_urls_from_html_multiple(self):
        input_url = "https://crawler-test.com"
        input_body = """
        <html>
            <body>
                <a href="/home">Home</a>
                <a href="https://external.com/docs">Docs</a>
                <a href="/contact">Contact</a>
            </body>
        </html>
        """
        actual = get_urls_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com/home",
            "https://external.com/docs",
            "https://crawler-test.com/contact",
        ]
        self.assertEqual(actual, expected)

    # 4. Handle missing href attribute safely
    def test_get_urls_from_html_missing_href(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><a>No href tag</a><a href="/valid">Valid</a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/valid"]
        self.assertEqual(actual, expected)
    
    # 5. No links at all
    def test_get_urls_from_html_no_links(self):
        input_url = "https://crawler-test.com"
        input_body = "<html><body><h1>No links on this page</h1></body></html>"
        actual = get_urls_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)


    # TESTS BELOW ARE FOR THE get_images_from_html function
    def test_get_images_from_html_relative(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/logo.png"]
        self.assertEqual(actual, expected)

    # 2. Absolute image src
    def test_get_images_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img src="https://cdn.crawler-test.com/banner.jpg" alt="Banner"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://cdn.crawler-test.com/banner.jpg"]
        self.assertEqual(actual, expected)

    # 3. Multiple images
    def test_get_images_from_html_multiple(self):
        input_url = "https://crawler-test.com"
        input_body = """
        <html>
            <body>
                <img src="/images/header.png" alt="Header" />
                <img src="https://cdn.example.com/footer.svg" alt="Footer" />
            </body>
        </html>
        """
        actual = get_images_from_html(input_body, input_url)
        expected = [
            "https://crawler-test.com/images/header.png",
            "https://cdn.example.com/footer.svg",
        ]
        self.assertEqual(actual, expected)

    # 4. Handle missing src attribute safely
    def test_get_images_from_html_missing_src(self):
        input_url = "https://crawler-test.com"
        input_body = '<html><body><img alt="Missing src" /><img src="/valid.png" /></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://crawler-test.com/valid.png"]
        self.assertEqual(actual, expected)

    #5. no images at all
    def test_get_images_from_html_no_images(self):
        input_url = "https://crawler-test.com"
        input_body = "<html><body><p>No images on this page</p></body></html>"
        actual = get_images_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    # -----TESTS FOR extract_page_data FUNCTION -------

    # 1. Standard full page data extraction
    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    # 2. Main tag priority for paragraphs & h2 fallback for heading
    def test_extract_page_data_fallbacks_and_priorities(self):
        input_url = "https://crawler-test.com/blog"
        input_body = """<html><body>
            <h2>Fallback Subheading</h2>
            <p>Outside paragraph.</p>
            <main>
                <p>Priority paragraph inside main.</p>
            </main>
            <a href="https://external.com/docs">External</a>
            <img src="https://cdn.example.com/logo.png" />
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com/blog",
            "heading": "Fallback Subheading",
            "first_paragraph": "Priority paragraph inside main.",
            "outgoing_links": ["https://external.com/docs"],
            "image_urls": ["https://cdn.example.com/logo.png"],
        }
        self.assertEqual(actual, expected)

    # 3. Multiple links and images (relative and absolute)
    def test_extract_page_data_multiple_links_and_images(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
            <h1>Multi Assets</h1>
            <p>Content goes here.</p>
            <a href="/about">About</a>
            <a href="https://other.com/help">Help</a>
            <img src="/img/1.png" />
            <img src="/img/2.jpg" />
        </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Multi Assets",
            "first_paragraph": "Content goes here.",
            "outgoing_links": [
                "https://crawler-test.com/about",
                "https://other.com/help",
            ],
            "image_urls": [
                "https://crawler-test.com/img/1.png",
                "https://crawler-test.com/img/2.jpg",
            ],
        }
        self.assertEqual(actual, expected)

    # 4. Completely empty HTML string
    def test_extract_page_data_empty_html(self):
        input_url = "https://crawler-test.com"
        input_body = ""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)

    # 5. HTML with tags present but missing target content / attributes
    def test_extract_page_data_no_content(self):
        input_url = "https://crawler-test.com"
        input_body = "<html><body><div>Just a div</div><a>Invalid link</a><img alt='no src' /></body></html>"
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": [],
        }
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()