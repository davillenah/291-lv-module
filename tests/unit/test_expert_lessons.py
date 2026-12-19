"""CHG-050: the design lessons of real projects seed the expert memory as lessons, never as defaults."""
import unittest
from pathlib import Path

from lvharness.knowledge.repository import KnowledgeBase

EXPERTS = Path(__file__).resolve().parents[2] / "knowledge" / "experts"


class ExpertLessonsTest(unittest.TestCase):
    def test_every_expert_has_lessons_that_say_they_are_not_defaults(self):
        for path in sorted(EXPERTS.glob("*.json")):
            lessons = [e for e in KnowledgeBase(path).entries if e.status == "lesson"]
            self.assertTrue(lessons, path.name)
            for entry in lessons:
                self.assertTrue(entry.finding.startswith("Lesson, not a default"), entry.id)
                self.assertTrue(entry.sources, entry.id)

    def test_a_lesson_is_found_by_the_council(self):
        found = KnowledgeBase(EXPERTS / "lv-protection.json").search("rated current design")
        self.assertEqual([e.topic for e in found], ["rated current"])
        self.assertFalse(KnowledgeBase(EXPERTS / "lv-protection.json").needs_research("Which rated current is chosen for a breaker from the design current?"))


if __name__ == "__main__":
    unittest.main()
