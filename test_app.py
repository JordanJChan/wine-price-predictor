import unittest

from app import app, example


class PredictionTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"status": "ok"})

    def test_assets(self):
        for filename in ("app.js", "style.css", "vineyard.svg"):
            with self.client.get("/static/" + filename) as response:
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.data)

    def test_initial_form_is_blank(self):
        page = self.client.get("/").data
        self.assertEqual(page.count(b'value=""'), 7)
        self.assertNotIn(b'class="price"', page)
        self.assertIn(b'href="/?example=1">Load example', page)

    def test_load_example(self):
        page = self.client.get("/?example=1").get_data(as_text=True)
        for value in example.values():
            self.assertIn(f'value="{value}"', page)
        self.assertIn("$28.44", page)
        self.assertIn('href="/">Clear', page)

    def test_example(self):
        response = self.client.post("/", data=example)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"$28.44", response.data)

    def test_different_wine(self):
        wine = dict(points="84", vintage="2011", country="italy",
                    province="Sicily & Sardinia", region_1="Sicilia",
                    variety="White Blend", winery="Feudi del Pisciotto")
        self.assertIn(b"$16.94", self.client.post("/", data=wine).data)

    def test_missing_optional_fields(self):
        response = self.client.post("/", data=dict(example, vintage="", region_1=""))
        self.assertEqual(response.status_code, 200)
        self.assertRegex(response.data, rb'\$[0-9]+\.[0-9]{2}')

    def test_invalid_input(self):
        for changes in ({"points": "105"}, {"points": "abc"}, {"vintage": "1500"},
                        {"winery": "  "}, {"country": ""}):
            response = self.client.post("/", data=dict(example, **changes))
            self.assertEqual(response.status_code, 400)
            self.assertIn(b'role="alert"', response.data)

    def test_suggestions(self):
        self.assertIn("Cinnabar", self.client.get("/suggest/winery?q=cinna").json)
