import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from seed_data import seed_demo_data
import tools


class AssistantDatabaseAndToolsTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test_assistant.db"
        seed_demo_data(db_path=self.db_path, force=True)
        self.token = tools.set_active_db_path(self.db_path)

    def tearDown(self):
        tools.reset_active_db_path(self.token)
        self.tmpdir.cleanup()

    def test_naveen_profile_seeded(self):
        profile = tools.get_user_profile()
        self.assertEqual(profile["full_name"], "Naveen Kumar")
        self.assertEqual(profile["company"], "Excel Polytechnic College")
        self.assertGreaterEqual(len(profile["goals"]), 4)
        self.assertIn("college", profile["preferences"])

    def test_monday_to_friday_timetable_seeded(self):
        monday = date.today() - timedelta(days=date.today().weekday())
        friday = monday + timedelta(days=4)
        cal = tools.list_calendar_events(monday.isoformat(), friday.isoformat())
        titles = [e["title"] for e in cal["events"]]
        self.assertGreaterEqual(cal["count"], 30)
        self.assertTrue(any("Probability and Statistics" in t for t in titles))
        self.assertTrue(any("Data Structures using Python" in t for t in titles))
        self.assertTrue(any("R Programming" in t for t in titles))
        self.assertTrue(any("Data Exploration and Visualization" in t for t in titles))
        self.assertTrue(any("Embedded Systems and IoT" in t for t in titles))
        self.assertTrue(any("Real Time Mini Project" in t for t in titles))

    def test_create_and_update_study_task(self):
        created = tools.create_task(
            title="Revise Bayes Theorem notes",
            due_date="tomorrow",
            due_time="19:00",
            priority="high",
            category="study",
        )
        self.assertTrue(created["created"])
        task_id = created["task"]["id"]
        self.assertEqual(created["task"]["category"], "study")

        updated = tools.update_task_status(task_id=task_id, status="done")
        self.assertTrue(updated["updated"])
        self.assertEqual(updated["task"]["status"], "done")

    def test_calendar_conflict_detection_with_class(self):
        monday = date.today() - timedelta(days=date.today().weekday())
        res = tools.create_calendar_event(
            title="Extra Placement Mock Call",
            event_date=monday.isoformat(),
            start_time="09:15",
            end_time="10:00",
            event_type="study",
        )
        self.assertTrue(res["created"])
        self.assertGreaterEqual(len(res["conflicts"]), 1)
        self.assertIn("Probability and Statistics", res["conflicts"][0]["title"])

    def test_email_draft_and_search_tools(self):
        emails = tools.list_emails(unread_only=True)
        self.assertGreaterEqual(emails["count"], 4)
        first_id = emails["emails"][0]["id"]

        saved = tools.save_email_draft(
            email_id=first_id,
            draft_reply="Hi Sir, Arjun and I will demo the IoT + Python module at 3:10 PM!",
            mark_as_read=True,
        )
        self.assertTrue(saved["saved"])
        self.assertEqual(saved["email"]["is_unread"], 0)
        self.assertIn("IoT + Python", saved["email"]["draft_reply"])

        notes = tools.search_notes("AIML")
        self.assertGreaterEqual(notes["count"], 1)

        contacts = tools.search_contacts("Appa")
        self.assertEqual(contacts["count"], 1)
        self.assertEqual(contacts["contacts"][0]["relationship"], "Family")

    def test_demo_fallback_agent(self):
        from agent import _run_demo_fallback

        reply, tools_used = _run_demo_fallback("Give me my morning briefing")
        self.assertIn("Executive Briefing", reply)
        self.assertIn("get_daily_briefing", tools_used)

    def test_vercel_entrypoint_and_tmp_db(self):
        import os
        import importlib
        import config

        project_root = BACKEND_DIR.parent
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))

        old_vercel = os.environ.get("VERCEL")
        old_db = os.environ.get("DATABASE_PATH")
        try:
            os.environ["VERCEL"] = "1"
            os.environ.pop("DATABASE_PATH", None)
            db_path = config.get_database_path()
            self.assertEqual(db_path.name, "assistant.db")
            self.assertEqual(db_path.parent, Path(tempfile.gettempdir()))

            api_mod = importlib.import_module("api.index")
            self.assertTrue(hasattr(api_mod, "app"))
        finally:
            if old_vercel is None:
                os.environ.pop("VERCEL", None)
            else:
                os.environ["VERCEL"] = old_vercel
            if old_db is not None:
                os.environ["DATABASE_PATH"] = old_db


if __name__ == "__main__":
    unittest.main()
