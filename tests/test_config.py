"""
A module for testing pisek itself. The strategy is to take a functioning
fixture of a task and then break it in various small ways to see whether
pisek catches the problem.
"""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pisek.config.task_config import BuildSection, load_config
from pisek.user_errors import TaskConfigError
from tests.util import modify_config
from tests.test_cms import TestSumCMS


class TestRunSubdir(unittest.TestCase):
    def load_build(self, options: str) -> BuildSection:
        with TemporaryDirectory() as task_dir:
            Path(task_dir, "config").write_text(
                "[task]\nversion=v3\n"
                "[tests]\nin_gen=\nout_check=diff\n"
                "[solution_solve]\nprimary=yes\n"
                f"[run_solution]\n{options}\n"
            )
            return load_config(task_dir, None, "config").solutions["solve"].run.build

    def test_auto_build(self) -> None:
        for options, expected in (
            ("", "solve"),
            ("subdir=", "solve"),
            ("subdir=.", "solve"),
            ("subdir=solutions", "solutions/solve"),
        ):
            with self.subTest(options=options):
                build = self.load_build(options)
                self.assertEqual(build.program_name, expected)
                self.assertEqual(build.section_name, f"build_solution:{expected}")
                self.assertEqual([source.path for source in build.sources], [expected])

    def test_invalid_explicit_build(self) -> None:
        with self.assertRaisesRegex(TaskConfigError, "Program name must start"):
            self.load_build("subdir=.\nbuild=solution:./solve")


class TestMissingTest(TestSumCMS):
    def expecting_success(self) -> bool:
        return False

    def modify_task(self) -> None:
        def modification_fn(raw_config):
            del raw_config["test01"]

        modify_config(self.task_dir, modification_fn)


class TestExtraConfigKeys(TestSumCMS):
    def expecting_success(self) -> bool:
        return False

    def modify_task(self) -> None:
        def modification_fn(raw_config):
            raw_config["task"]["foo"] = "bar"

        modify_config(self.task_dir, modification_fn)


class TestExtraConfigKeysInTest(TestSumCMS):
    def expecting_success(self) -> bool:
        return False

    def modify_task(self) -> None:
        def modification_fn(raw_config):
            raw_config["test01"]["foo"] = "bar"

        modify_config(self.task_dir, modification_fn)


class TestExtraConfigSection(TestSumCMS):
    def expecting_success(self) -> bool:
        return False

    def modify_task(self) -> None:
        def modification_fn(raw_config):
            raw_config.add_section("baz")
            raw_config["baz"]["foo"] = "bar"

        modify_config(self.task_dir, modification_fn)


if __name__ == "__main__":
    unittest.main()
