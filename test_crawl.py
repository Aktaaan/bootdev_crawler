#⁂ : projects/webcrawler/test_crawl.py
#⁂ : uv run -m unittest -- in command line to run tests

import unittest
from crawl import normalize_url, get_h1_from_html, get_first_paragraph_from_html, get_urls_from_html, get_images_from_html, extract_page_data


class TestCrawl(unittest.TestCase):
    # normalize tests
    def test_normalize_url(self):
        input_url = "https://blog.boot.dev/path"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_http_no_slash(self):
        input_url = "http://blog.boot.dev/path"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    def test_normalize_url_https_slash(self):
        input_url = "https://blog.boot.dev/path/"
        actual = normalize_url(input_url)
        expected = "blog.boot.dev/path"
        self.assertEqual(actual, expected)

    # HTML tests       
    def test_get_h1_from_html_basic(self):
        input_body = '<html><body><h1>Test Title</h1></body></html>'
        actual = get_h1_from_html(input_body)
        expected = "Test Title"
        self.assertEqual(actual, expected)

    def test_get_h1_from_html_blank(self):
        input_body = ""
        actual = get_h1_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_h1_from_html_fubar(self):
        input_body = '<html><body><h1>Fubar</h1></body></html>'
        actual = get_h1_from_html(input_body)
        expected = "Fubar"
        self.assertEqual(actual, expected)

    # 3 more tests
    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = '''<html><body>
        <p>Outside paragraph.</p>
                <main>
                <p>Main paragraph.</p>
            </main>
            </body></html>'''
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_no_html(self):
        input_body = ""
        actual = get_first_paragraph_from_html(input_body)
        expected = ""
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_fafo(self):
        input_body = '''<html><body>
        <p>Outside paragraph.</p>
                <main>
                <p>We test for the things!</p>
            </main>
            </body></html>'''
        actual = get_first_paragraph_from_html(input_body)
        expected = "We test for the things!"
        self.assertEqual(actual, expected)
    
    # 3 more tests        
    def test_get_urls_from_html_absolute(self):
        input_url = "https://blog.boot.dev"
        input_body = '<html><body><a href="https://blog.boot.dev"><span>Boot.dev</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev"]
        self.assertEqual(actual, expected)
        
    def test_get_urls_from_html_notsecure(self):
        input_url = "http://www.theroastedroot.net/"
        input_body = '<html><body><a href="http://www.theroastedroot.net/"><span>theroastedroot.net</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["http://www.theroastedroot.net/"]
        self.assertEqual(actual, expected)

    def test_get_urls_from_html_realitive(self):
        input_url = "https://plasticity.xyz/"
        input_body = '<html><body><a href="/boots/is/mad/"><span>plasticity.xyz</span></a></body></html>'
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://plasticity.xyz/boots/is/mad/"]
        self.assertEqual(actual, expected)

    # 3 more tests
    def test_get_images_from_html_absolute(self):
        input_url = "https://blog.boot.dev"
        input_body = '<html><body><img src="/geezewtf/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://blog.boot.dev/geezewtf/logo.png"]
        self.assertEqual(actual, expected)

    def test_get_images_from_html_none(self):
        input_url = ""
        input_body = ''
        actual = get_images_from_html(input_body, input_url)
        expected = []
        self.assertEqual(actual, expected)

    def test_get_images_from_html_relative(self):
        input_url = "https://plasticity.xyz/"
        input_body = '<html><body><img src="/logo.png" alt="Logo"></body></html>'
        actual = get_images_from_html(input_body, input_url)
        expected = ["https://plasticity.xyz/logo.png"]
        self.assertEqual(actual, expected)

    # 3 more tests, data
    def test_extract_page_data_basic(self):
        input_url = "https://blog.boot.dev"
        input_body = '''<html><body>
            <h1>Test Title</h1>
            <p>This is the first paragraph.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>'''
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://blog.boot.dev",
            "h1": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://blog.boot.dev/link1"],
            "image_urls": ["https://blog.boot.dev/image1.jpg"]
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_empty(self):
        input_url = ""
        input_body = ''
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "",
            "h1": "",
            "first_paragraph": "",
            "outgoing_links": [],
            "image_urls": []
        }
        self.assertEqual(actual, expected)

    def test_extract_page_data_notsecure(self):
        input_url = "http://blog.boot.dev"
        input_body = '''<html><body>
            <h1>Epic Title</h1>
            <p>The most insightful comment ever.</p>
            <a href="/link1">Link 1</a>
            <img src="/image1.jpg" alt="Image 1">
        </body></html>'''
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "http://blog.boot.dev",
            "h1": "Epic Title",
            "first_paragraph": "The most insightful comment ever.",
            "outgoing_links": ["http://blog.boot.dev/link1"],
            "image_urls": ["http://blog.boot.dev/image1.jpg"]
        }
        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()