import unittest
from backend.core import analyze_resume, data, recommend, roadmap, score_job, skills_in
from backend.evaluation import precision_at_k, ndcg_at_k, extraction_f1
from backend.advisor import answer


class CoreTests(unittest.TestCase):
    def test_aliases_and_resume(self):
        self.assertIn("Scikit-learn",skills_in("Built models with sklearn"))
        profile=analyze_resume("Skills\nPython, SQL\nProjects\nAnalyzed sales data")
        self.assertEqual(profile["skills"],["Python","SQL"])
        self.assertIn("sales data",profile["sections"]["projects"])

    def test_ranking_and_correction(self):
        result=recommend("Skills\nPython SQL Pandas",top_k=2)
        self.assertEqual(result["matches"][0]["job"]["id"],"J001")
        corrected=recommend("Skills\nPython SQL Pandas",confirmed_skills=["Python"],top_k=1)
        self.assertEqual(corrected["profile"]["skills"],["Python"])
        self.assertIn("SQL",corrected["matches"][0]["missing_required"])

    def test_weights_redistribute(self):
        job={**data("jobs")[0],"required_skills":[],"experience_months":None,"education":""}
        result=score_job("Python",analyze_resume("Python"),job)
        self.assertEqual(set(result["factors"]),{"text_similarity"})

    def test_roadmap(self):
        match=recommend("Python SQL",top_k=1)["matches"][0]
        self.assertTrue(roadmap(match))

    def test_roadmap_covers_missing_skills_without_curated_resource(self):
        match=next(item for item in recommend("Python SQL")["matches"] if item["job"]["id"] == "J003")
        steps=roadmap(match)
        self.assertEqual({step["skill"] for step in steps} & set(match["missing_required"]), set(match["missing_required"]))

    def test_metrics(self):
        self.assertEqual(precision_at_k(["a","b"],{"a"},2),.5)
        self.assertEqual(ndcg_at_k(["a","b"],{"a":2,"b":1},2),1)
        self.assertAlmostEqual(extraction_f1({"Python","SQL"},{"Python"}),2/3)

    def test_advisor_cites_resources(self):
        result=answer("What should I learn for data analysis?", "Python SQL")
        self.assertEqual(result["generation_mode"], "template")
        self.assertTrue(any(source["type"] == "resource" for source in result["sources"]))


if __name__=="__main__": unittest.main()
