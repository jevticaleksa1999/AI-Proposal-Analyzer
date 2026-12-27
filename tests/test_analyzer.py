import json
import tempfile
import unittest
from pathlib import Path

from analyzer.models import Profile
from analyzer.proposal_suggester import analyze_job
from analyzer.profile_repository import load_profile
from app import create_app


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.profile = Profile("Demo", "Developer", ["python", "react"], ["teamwork"])

    def test_matched_and_missing_technical(self):
        r = analyze_job("Python, Docker and React", self.profile)
        self.assertEqual(r.matched_tech, ["python", "react"])
        self.assertEqual(r.missing_tech, ["docker"])

    def test_missing_soft(self):
        r = analyze_job("Teamwork and time management", self.profile)
        self.assertEqual(r.matched_soft, ["teamwork"])
        self.assertEqual(r.missing_soft, ["time management"])

    def test_word_boundaries(self):
        r = analyze_job("digital JavaScript MySQL", self.profile)
        self.assertEqual(r.job_tech_skills, ["javascript", "mysql"])

    def test_symbolic_skills_and_aliases(self):
        r = analyze_job("C++, C#, .NET, React.js, NodeJS, REST APIs", self.profile)
        self.assertEqual(r.job_tech_skills, [".net", "c#", "c++", "node.js", "react", "rest api"])

    def test_custom_skills(self):
        p = Profile("Demo", "Analyst", ["custom tool"], [])
        self.assertEqual(analyze_job("CUSTOM TOOL", p).matched_tech, ["custom tool"])

    def test_profile_aliases(self):
        p = Profile("Demo", "Developer", ["ReactJS"], [])
        self.assertEqual(analyze_job("React", p).matched_tech, ["react"])

    def test_stop_words(self):
        r = analyze_job("the the the reporting reporting and are", self.profile)
        self.assertEqual(r.common_keywords, ["reporting"])

    def test_no_unfounded_claim(self):
        r = analyze_job("Docker", self.profile)
        self.assertNotIn("I have", " ".join(r.suggestions))

    def test_empty_description(self):
        r = analyze_job("", self.profile)
        self.assertEqual(r.job_tech_skills, [])
        self.assertEqual(r.missing_tech, [])


class ProfileTests(unittest.TestCase):
    def test_default_profile(self):
        self.assertTrue(load_profile().name)

    def test_invalid_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "profile.json"
            path.write_text(json.dumps({"name": "Demo", "title": "Developer",
                                        "tech_skills": "Python", "soft_skills": []}))
            with self.assertRaises(ValueError):
                load_profile(path)


class WebTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parent.parent
        self.client = create_app({"TESTING": True,
                                  "PROFILE_PATH": root / "data/profile.example.json"}).test_client()

    def test_get(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_post(self):
        response = self.client.post("/", data={"job_description": "Python and Docker"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"docker", response.data)
        self.assertIn(b"Not in profile (tech)", response.data)

    def test_blank(self):
        self.assertEqual(self.client.post("/", data={"job_description": "  "}).status_code, 400)

    def test_oversized(self):
        self.assertEqual(self.client.post("/", data={"job_description": "x" * 20001}).status_code, 400)

    def test_request_limit(self):
        self.assertEqual(self.client.post("/", data={"job_description": "x" * 300000}).status_code, 413)

    def test_escaped_output(self):
        response = self.client.post("/", data={"job_description": "<script>alert(1)</script>"})
        self.assertNotIn(b"<script>alert(1)</script>", response.data)
        self.assertIn(b"&lt;script&gt;", response.data)

    def test_bad_profile(self):
        client = create_app({"TESTING": True, "PROFILE_PATH": "nonexistent.json"}).test_client()
        response = client.get("/")
        self.assertEqual(response.status_code, 500)
        self.assertIn(b"Unable to load the profile", response.data)


if __name__ == "__main__":
    unittest.main()
