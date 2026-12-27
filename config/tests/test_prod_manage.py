import importlib.util
from pathlib import Path
from unittest import mock

from django.test import SimpleTestCase

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "prod_manage.py"
spec = importlib.util.spec_from_file_location("prod_manage", SCRIPT)
prod_manage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prod_manage)


class CommandAllowlistTests(SimpleTestCase):
    def test_allowed_commands_pass(self):
        for command in ("migrate", "showmigrations", "createsuperuser"):
            with self.subTest(command=command):
                self.assertIsNone(prod_manage.validate_command([command]))

    def test_other_commands_are_refused(self):
        for command in ("shell", "flush", "dbshell", "loaddata", "seed_demo"):
            with self.subTest(command=command):
                self.assertIsNotNone(prod_manage.validate_command([command]))

    def test_missing_command_is_refused(self):
        self.assertIsNotNone(prod_manage.validate_command([]))

    def test_settings_override_is_refused(self):
        self.assertIsNotNone(prod_manage.validate_command(["migrate", "--settings=x"]))
        self.assertIsNotNone(prod_manage.validate_command(["migrate", "--database", "other"]))


class EnvironmentTests(SimpleTestCase):
    def test_prod_database_url_becomes_database_url_and_debug_is_false(self):
        env = prod_manage.build_environment(
            {"PROD_DATABASE_URL": "postgres://x", "SECRET_KEY": "s", "DEBUG": "True"}
        )
        self.assertEqual(env["DATABASE_URL"], "postgres://x")
        self.assertEqual(env["DEBUG"], "False")
        self.assertNotIn("PROD_DATABASE_URL", env)

    def test_missing_prod_database_url_is_an_error(self):
        with self.assertRaises(ValueError):
            prod_manage.build_environment({"SECRET_KEY": "s"})

    def test_parse_ignores_comments_and_quotes(self):
        path = Path(__file__).resolve().parent / "tmp_env_test.txt"
        path.write_text('# yorum\nSECRET_KEY="abc"\n\nPROD_DATABASE_URL=\'postgres://y\'\n', encoding="utf-8")
        try:
            values = prod_manage.parse_env_file(path)
        finally:
            path.unlink()
        self.assertEqual(values, {"SECRET_KEY": "abc", "PROD_DATABASE_URL": "postgres://y"})

    def test_invalid_line_error_does_not_echo_its_content(self):
        path = Path(__file__).resolve().parent / "tmp_env_bad.txt"
        path.write_text("GIZLI-DEGER-SATIRI\n", encoding="utf-8")
        try:
            with self.assertRaises(ValueError) as raised:
                prod_manage.parse_env_file(path)
        finally:
            path.unlink()
        self.assertNotIn("GIZLI", str(raised.exception))


class MainTests(SimpleTestCase):
    def test_refused_command_exits_without_reading_env(self):
        with mock.patch("builtins.input") as asked:
            self.assertEqual(prod_manage.main(["shell"]), 2)
            asked.assert_not_called()

    def test_declined_confirmation_does_not_run_command(self):
        with mock.patch.object(prod_manage, "ENV_FILE") as env_file, \
             mock.patch.object(prod_manage, "parse_env_file", return_value={"PROD_DATABASE_URL": "postgres://z"}), \
             mock.patch("builtins.input", return_value="h"), \
             mock.patch("builtins.print"):
            env_file.exists.return_value = True
            self.assertEqual(prod_manage.main(["migrate"]), 1)