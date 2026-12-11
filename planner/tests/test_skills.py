"""The atlas is evidence, not a menu: every row is a real repo, and every path is honest about time."""

import unittest
import csv
import pathlib

from planner import skills


class AtlasTest(unittest.TestCase):
    def test_the_csv_on_disk_is_what_the_code_reads(self):
        rows = skills.catalogue()
        self.assertEqual(len(rows), 50)
        path = pathlib.Path(skills.__file__).with_name("data") / "ai-skills.csv"
        with path.open(newline="", encoding="utf-8") as handle:
            written = list(csv.DictReader(handle))
        self.assertEqual(sum(len(row["repositories"]) for row in rows), len(written))

    def test_every_repository_carries_its_provenance(self):
        for row in skills.catalogue():
            for repo in row["repositories"]:
                self.assertTrue(repo["url"].startswith("https://github.com/"), repo)
                self.assertTrue(repo["licence"], repo)
                self.assertTrue(row["verified_on"], repo)

    def test_a_skill_short_of_ten_says_so_instead_of_padding(self):
        short = [row for row in skills.catalogue() if row["short"]]
        for row in short:
            self.assertEqual(len(row["repositories"]), 10 - row["short"])
            self.assertLess(len(row["repositories"]), 10)

    def test_unknown_inputs_are_refused_rather_than_guessed(self):
        with self.assertRaises(ValueError):
            skills.plan_for("wizard", "job", 6)
        with self.assertRaises(ValueError):
            skills.plan_for("software", "vibes", 6)
        with self.assertRaises(ValueError):
            skills.plan_for("software", "job", 0)


class WiringTest(unittest.TestCase):
    """The atlas and the planner must speak about the same 72 areas."""

    def test_every_skill_maps_to_real_plan_areas(self):
        from planner.extract import areas
        real = {area["id"] for area in areas()}
        for row in skills.catalogue():
            self.assertIn(row["id"], skills.SKILL_AREAS, f"{row['id']} serves no plan area")
            unknown = set(skills.SKILL_AREAS[row["id"]]) - real
            self.assertFalse(unknown, f"{row['id']} names areas that do not exist: {unknown}")

    def test_every_skill_has_something_to_show(self):
        for row in skills.catalogue():
            self.assertIn(row["id"], skills.PROJECTS)
            self.assertTrue(skills.PROJECTS[row["id"]].strip())

    def test_a_goal_spine_only_names_skills_in_the_atlas(self):
        known = {row["id"] for row in skills.catalogue()}
        for goal, spine in skills.SPINE.items():
            self.assertEqual(set(spine) - known, set(), goal)


class PathTest(unittest.TestCase):
    def test_the_same_inputs_give_the_same_path(self):
        first = skills.plan_for("data", "build", 12)
        second = skills.plan_for("data", "build", 12)
        self.assertEqual(skills.render_markdown(first), skills.render_markdown(second))

    def test_a_path_fits_the_hours_a_person_has(self):
        for background in skills.BACKGROUNDS:
            for goal in skills.GOALS:
                for hours in (4, 10, 20):
                    path = skills.plan_for(background, goal, hours)
                    self.assertLessEqual(path["hours"], path["hours_per_week"] * 52 * 6, (background, goal, hours))
                    self.assertEqual(path["weeks"], -(-path["hours"] // path["hours_per_week"]))
                    for phase in path["phases"]:
                        self.assertEqual(sum(skill["hours"] for skill in phase["skills"]), phase["hours"])

    def test_prerequisites_are_learned_before_what_needs_them(self):
        for background in skills.BACKGROUNDS:
            for goal in skills.GOALS:
                path = skills.plan_for(background, goal, 8)
                seen = set()
                for phase in path["phases"]:
                    for skill in phase["skills"]:
                        for prereq in (skills.by_id(skill["id"]) or {}).get("prereqs", []):
                            if prereq in {s["id"] for phase_ in path["phases"] for s in phase_["skills"]}:
                                self.assertIn(prereq, seen, (skill["id"], prereq))
                        seen.add(skill["id"])

    def test_a_path_never_recommends_the_same_skill_twice(self):
        for goal in skills.GOALS:
            path = skills.plan_for("software", goal, 10)
            ids = [skill["id"] for phase in path["phases"] for skill in phase["skills"]]
            self.assertEqual(len(ids), len(set(ids)))

    def test_a_language_preference_keeps_paths_working(self):
        path = skills.plan_for("creative", "freelance", 8, language="TypeScript")
        self.assertEqual(path["language"], "TypeScript")
        for phase in path["phases"]:
            for skill in phase["skills"]:
                self.assertTrue(skill["repositories"])

    def test_known_skills_are_not_taught_again(self):
        plain = skills.plan_for("software", "job", 10)
        known = skills.plan_for("software", "job", 10, known=["python-sql"])
        taught = [skill["id"] for phase in known["phases"] for skill in phase["skills"]]
        self.assertNotIn("python-sql", taught)
        self.assertLessEqual(known["hours"], plain["hours"])


class PlanTest(unittest.TestCase):
    def _plan(self):
        return {
            "title": "A marketplace for local trades",
            "required": ["T3", "R2", "A2", "S2"],
            "scope": [{"id": "T3"}, {"id": "R2"}],
        }

    def test_a_plan_gets_skills_that_serve_its_own_areas(self):
        data = skills.for_plan(self._plan(), limit=5)
        self.assertEqual(len(data["skills"]), 5)
        catalogue_ids = {row["id"] for row in skills.catalogue()}
        for skill in data["skills"]:
            self.assertIn(skill["id"], catalogue_ids)
            self.assertTrue(skill["areas"])
            self.assertTrue(set(skill["areas"]) & set(self._plan()["required"]))
            self.assertTrue(skill["repositories"])

    def test_the_note_does_not_pretend_a_listing_is_a_recommendation(self):
        data = skills.for_plan(self._plan())
        self.assertIn("not an endorsement", data["note"])
        self.assertEqual(data["verified_on"], skills.verified_on())

    def test_a_plan_with_no_areas_is_served_by_the_core(self):
        data = skills.for_plan({"title": "x"})
        self.assertEqual(len(data["skills"]), 5)
        self.assertEqual(data["skills"][0]["area_titles"], ["the core every plan needs"])


if __name__ == "__main__":
    unittest.main()
