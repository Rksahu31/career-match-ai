import tempfile
import unittest
from pathlib import Path
from backend import storage


class StorageTests(unittest.TestCase):
    def test_account_and_dashboard_roundtrip(self):
        original=storage.DB_PATH
        with tempfile.TemporaryDirectory() as directory:
            storage.DB_PATH=Path(directory)/"test.db"
            try:
                storage.initialize()
                user=storage.register("Student@example.com","long-passphrase-123")
                token=storage.login("student@example.com","long-passphrase-123")
                self.assertEqual(storage.user_for_token(token),user)
                storage.update_profile(user,preferred_category="Machine Learning",confirmed_skills=["Python"])
                self.assertEqual(storage.profile(user)["confirmed_skills"],["Python"])
                storage.save_job(user,"J002")
                self.assertEqual(storage.saved_jobs(user),["J002"])
                storage.set_progress(user,"Python",True)
                self.assertTrue(storage.progress(user)["Python"])
                resume_id=storage.save_resume(user,"resume.txt","Python SQL",{"skills":["Python","SQL"]})
                self.assertEqual(storage.get_resume(user,resume_id)["text"],"Python SQL")
                self.assertEqual(len(storage.resumes(user)),1)
                self.assertTrue(storage.delete_resume(user,resume_id))
                storage.logout(token)
                self.assertIsNone(storage.user_for_token(token))
                storage.delete_account(user)
            finally:
                storage.DB_PATH=original


if __name__=="__main__": unittest.main()
