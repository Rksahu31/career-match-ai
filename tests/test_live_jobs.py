import unittest
from unittest.mock import patch

from backend.public import _india_internships_for_window
from backend.core import recommend, roadmap
from backend.api import RoadmapRequest, learning_plan
from backend.llm import generate_advice


class LiveJobsTests(unittest.TestCase):
    def test_real_employer_and_apply_link_reach_ranked_match(self):
        payload = {"results": [{"id": 248094, "title": "Python Internship",
                                "company": "Example Employer", "city": "Bengaluru",
                                "type": "internship", "skills": "Python, SQL",
                                "url": "https://www.cos.youth4work.com/jobs/248094"}]}
        with patch("backend.public._post_json", return_value=payload):
            jobs = _india_internships_for_window("python", "India", 123456)
        self.assertEqual(jobs[0]["company"], "Example Employer")
        self.assertEqual(jobs[0]["source"], "Youth4work")
        self.assertFalse(jobs[0]["is_demo"])
        self.assertEqual(jobs[0]["required_skills"], ["Python", "SQL"])
        match = recommend("Python and SQL projects", jobs=jobs)["matches"][0]
        self.assertEqual(match["job"]["apply_url"], jobs[0]["apply_url"])
        self.assertEqual(match["required_coverage"], 100)

    def test_roadmap_accepts_live_job_id_from_older_frontend(self):
        job = {"id": "y4w-248094", "title": "Python Intern", "company": "Example Employer",
               "location": "Bengaluru, India", "description": "Work with Python and SQL",
               "required_skills": ["Python", "SQL"], "preferred_skills": [],
               "apply_url": "https://www.cos.youth4work.com/jobs/248094", "source": "Youth4work"}
        with patch("backend.api.live_jobs", return_value={"items": [job], "status": "live_india"}):
            result = learning_plan(RoadmapRequest(resume_text="Python projects", job_id=job["id"]), 1)
        self.assertEqual(result["job"]["company"], "Example Employer")
        self.assertEqual(result["weeks"][0]["skill"], "SQL")

    def test_advice_redacts_contact_details_without_crashing(self):
        with patch("backend.llm._generate", side_effect=lambda prompt: prompt):
            prompt = generate_advice("What projects should I build?", ["Python"], [],
                                     {"projects": "Built an API. Reach me at a@b.com or 555-123-4567"})
        self.assertIn("Built an API", prompt)
        self.assertIn("[email]", prompt)
        self.assertIn("[phone]", prompt)
        self.assertNotIn("a@b.com", prompt)

    def test_roadmap_gives_project_step_when_all_listed_skills_covered(self):
        job = {"id": "y4w-1", "title": "Python Intern", "company": "Example Employer",
               "description": "Work with Python", "required_skills": ["Python"],
               "preferred_skills": [], "location": "India"}
        match = recommend("Python project", jobs=[job])["matches"][0]
        plan = roadmap(match)
        self.assertEqual([step["week_start"] for step in plan], [1, 2, 3])
        self.assertEqual([step["skill"] for step in plan],
                         ["Project planning", "Project implementation", "Project evidence"])
        self.assertIn("Python Intern", plan[0]["practical_task"])

    def test_ai_explanation_is_requested_separately_from_plan(self):
        job = {"id": "y4w-248094", "title": "Python Intern", "company": "Example Employer",
               "location": "Bengaluru, India", "description": "Work with Python",
               "required_skills": ["Python"], "preferred_skills": [],
               "apply_url": "https://www.cos.youth4work.com/jobs/248094", "source": "Youth4work"}
        with patch("backend.api.live_jobs", return_value={"items": [job], "status": "live_india"}), \
             patch("backend.llm.generate_roadmap_explanation", return_value="Three-week explanation") as explain:
            request = RoadmapRequest(resume_text="Python project", job_id=job["id"])
            plain = learning_plan(request, 1)
            self.assertIsNone(plain["generated_explanation"])
            explain.assert_not_called()
            with_ai = learning_plan(request.model_copy(update={"generate_explanation": True}), 1)
        self.assertEqual(with_ai["weeks"], plain["weeks"])
        self.assertEqual(with_ai["generated_explanation"], "Three-week explanation")


if __name__ == "__main__":
    unittest.main()
