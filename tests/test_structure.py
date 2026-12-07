import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "setup_server", ROOT / "bot" / "setup_server.py"
)
module = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = module
SPEC.loader.exec_module(module)


class StructureTests(unittest.TestCase):
    def test_expected_scale(self):
        self.assertEqual(len(module.CATEGORY_SPECS), 5)
        self.assertEqual(len(module.CHANNEL_SPECS), 17)
        self.assertEqual(len(module.ROLE_SPECS), 4)

    def test_names_are_unique(self):
        role_names = [item["name"] for item in module.ROLE_SPECS]
        category_names = [item["name"] for item in module.CATEGORY_SPECS]
        channel_names = [item[1] for item in module.CHANNEL_SPECS]
        self.assertEqual(len(role_names), len(set(role_names)))
        self.assertEqual(len(category_names), len(set(category_names)))
        self.assertEqual(len(channel_names), len(set(channel_names)))

    def test_every_channel_has_known_category_and_policy(self):
        categories = {item["name"] for item in module.CATEGORY_SPECS}
        policies = {"public", "readonly", "beta", "team"}
        for category, name, topic, kind, policy in module.CHANNEL_SPECS:
            self.assertIn(category, categories)
            self.assertTrue(name)
            self.assertIn(kind, {"text", "voice"})
            self.assertIn(policy, policies)

    def test_private_areas_have_explicit_private_policy(self):
        private = {
            (item[1], item[4])
            for item in module.CHANNEL_SPECS
            if item[4] in {"beta", "team"}
        }
        self.assertIn(("beta-testing", "beta"), private)
        self.assertIn(("team-dev", "team"), private)
        self.assertIn(("team-planning", "team"), private)
        self.assertIn(("team-voice", "team"), private)

    def test_readonly_channels_exist_and_have_staff_roles(self):
        readonly = {item[1] for item in module.CHANNEL_SPECS if item[4] == "readonly"}
        self.assertEqual(readonly, {"rules", "announcements", "project-catalog", "releases"})
        self.assertTrue({"مدیر پروژه", "توسعه‌دهنده"}.issubset(
            {item["name"] for item in module.ROLE_SPECS}
        ))

    def test_seed_messages_only_target_declared_channels(self):
        names = {item[1] for item in module.CHANNEL_SPECS}
        self.assertTrue(set(module.SEED_MESSAGES).issubset(names))


if __name__ == "__main__":
    unittest.main()
