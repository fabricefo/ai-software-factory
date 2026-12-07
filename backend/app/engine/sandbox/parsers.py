"""Output parsers for Pytest and npm test (Jest / Vitest / Mocha)."""

import re
from typing import List, Tuple
from app.schemas.sandbox import TestCaseResult, TestStatus


class PytestOutputParser:
    """Parses standard and verbose Pytest console outputs."""

    # Matches lines like: tests/test_skills.py::test_registry_load PASSED [ 25%]
    TEST_LINE_REGEX = re.compile(
        r"^([^\s:]+?\.py)::([^\s]+)\s+(PASSED|FAILED|SKIPPED|ERROR)(?:\s+\[\s*\d+%\])?",
        re.MULTILINE,
    )

    # Matches summary line like: === 3 passed, 1 failed, 2 skipped in 0.45s ===
    SUMMARY_REGEX = re.compile(
        r"=+\s*(.*?)\s+in\s+([\d\.]+)\s*s\s*=+",
        re.MULTILINE | re.IGNORECASE,
    )

    @classmethod
    def parse(cls, stdout: str, stderr: str = "") -> Tuple[int, int, int, int, int, List[TestCaseResult]]:
        """
        Parses pytest output.
        Returns: (total, passed, failed, skipped, errors, test_cases)
        """
        combined = f"{stdout}\n{stderr}"
        test_cases: List[TestCaseResult] = []

        # 1. Parse individual test cases
        for match in cls.TEST_LINE_REGEX.finditer(combined):
            file_path = match.group(1).strip()
            name = match.group(2).strip()
            status_str = match.group(3).strip().upper()

            if status_str == "PASSED":
                status = TestStatus.PASSED
            elif status_str == "FAILED":
                status = TestStatus.FAILED
            elif status_str == "SKIPPED":
                status = TestStatus.SKIPPED
            else:
                status = TestStatus.ERROR

            test_cases.append(
                TestCaseResult(
                    name=name,
                    file_path=file_path,
                    classname=file_path.replace("/", ".").rstrip(".py"),
                    status=status,
                    duration_seconds=0.0,
                )
            )

        # 2. Extract failure messages if any
        if "FAILURES" in combined:
            cls._extract_failure_messages(combined, test_cases)

        # 3. Parse summary metrics
        passed = sum(1 for t in test_cases if t.status == TestStatus.PASSED)
        failed = sum(1 for t in test_cases if t.status == TestStatus.FAILED)
        skipped = sum(1 for t in test_cases if t.status == TestStatus.SKIPPED)
        errors = sum(1 for t in test_cases if t.status == TestStatus.ERROR)

        summary_match = cls.SUMMARY_REGEX.search(combined)
        if summary_match:
            summary_text = summary_match.group(1).lower()
            p_m = re.search(r"(\d+)\s+passed", summary_text)
            f_m = re.search(r"(\d+)\s+failed", summary_text)
            s_m = re.search(r"(\d+)\s+skipped", summary_text)
            e_m = re.search(r"(\d+)\s+error", summary_text)

            if p_m:
                passed = int(p_m.group(1))
            if f_m:
                failed = int(f_m.group(1))
            if s_m:
                skipped = int(s_m.group(1))
            if e_m:
                errors = int(e_m.group(1))

        total = passed + failed + skipped + errors
        if total == 0 and test_cases:
            total = len(test_cases)

        return total, passed, failed, skipped, errors, test_cases

    @classmethod
    def _extract_failure_messages(cls, text: str, test_cases: List[TestCaseResult]) -> None:
        """Associates traceback sections with failed test cases."""
        failures_section = text.split("FAILURES")[-1].split("short test summary info")[0]
        for tc in test_cases:
            if tc.status in (TestStatus.FAILED, TestStatus.ERROR):
                pattern = re.compile(
                    r"_+\s+" + re.escape(tc.name) + r"\s+_+\n(.*?)(?=\n_+\s+|\n=+\s+|\Z)",
                    re.DOTALL,
                )
                m = pattern.search(failures_section)
                if m:
                    snippet = m.group(1).strip()
                    if snippet:
                        tc.error_message = snippet[:1000]
                elif f"FAILED {tc.file_path}::{tc.name}" in text:
                    # Fallback to short summary info line
                    for line in text.splitlines():
                        if f"FAILED {tc.file_path}::{tc.name}" in line:
                            tc.error_message = line.strip()
                            break


class NpmTestOutputParser:
    """Parses Jest, Vitest, and npm test outputs."""

    # Matches lines like: ✓ should calculate sum (2 ms) or √ test name (5ms)
    TEST_PASS_REGEX = re.compile(
        r"^\s*(?:✓|√|PASS)\s+(.*?)(?:\s+\(([0-9]+(?:\.[0-9]+)?)\s*(m?s)\))?$",
        re.MULTILINE,
    )

    # Matches lines like: ✕ should fail on invalid input (12 ms) or × test name
    TEST_FAIL_REGEX = re.compile(
        r"^\s*(?:✕|×|FAIL)\s+(.*?)(?:\s+\(([0-9]+(?:\.[0-9]+)?)\s*(m?s)\))?$",
        re.MULTILINE,
    )

    # Matches summary line like: Tests: 5 passed, 1 failed, 6 total
    SUMMARY_TESTS_REGEX = re.compile(
        r"Tests:\s+((?:(?:\d+\s+(?:passed|failed|skipped|todo)),?\s*)+)(?:,\s*(\d+)\s+total)?",
        re.MULTILINE | re.IGNORECASE,
    )

    @classmethod
    def parse(cls, stdout: str, stderr: str = "") -> Tuple[int, int, int, int, int, List[TestCaseResult]]:
        """
        Parses Jest / Vitest / npm test output.
        Returns: (total, passed, failed, skipped, errors, test_cases)
        """
        combined = f"{stdout}\n{stderr}"
        test_cases: List[TestCaseResult] = []

        # Find passed tests
        for match in cls.TEST_PASS_REGEX.finditer(combined):
            name = match.group(1).strip()
            # Ignore file header lines like "PASS src/App.test.tsx"
            if name.endswith(".ts") or name.endswith(".tsx") or name.endswith(".js") or name.endswith(".jsx"):
                continue
            duration = cls._parse_duration(match.group(2), match.group(3))
            test_cases.append(
                TestCaseResult(
                    name=name,
                    status=TestStatus.PASSED,
                    duration_seconds=duration,
                )
            )

        # Find failed tests
        for match in cls.TEST_FAIL_REGEX.finditer(combined):
            name = match.group(1).strip()
            if name.endswith(".ts") or name.endswith(".tsx") or name.endswith(".js") or name.endswith(".jsx"):
                continue
            duration = cls._parse_duration(match.group(2), match.group(3))
            test_cases.append(
                TestCaseResult(
                    name=name,
                    status=TestStatus.FAILED,
                    duration_seconds=duration,
                )
            )

        passed = sum(1 for t in test_cases if t.status == TestStatus.PASSED)
        failed = sum(1 for t in test_cases if t.status == TestStatus.FAILED)
        skipped = 0
        errors = 0

        # Parse summary stats if available
        summary_match = cls.SUMMARY_TESTS_REGEX.search(combined)
        if summary_match:
            breakdown = summary_match.group(1).lower()
            p_m = re.search(r"(\d+)\s+passed", breakdown)
            f_m = re.search(r"(\d+)\s+failed", breakdown)
            s_m = re.search(r"(\d+)\s+skipped", breakdown)

            if p_m:
                passed = int(p_m.group(1))
            if f_m:
                failed = int(f_m.group(1))
            if s_m:
                skipped = int(s_m.group(1))

        total = passed + failed + skipped + errors
        if total == 0 and test_cases:
            total = len(test_cases)

        return total, passed, failed, skipped, errors, test_cases

    @staticmethod
    def _parse_duration(val: str, unit: str) -> float:
        if not val:
            return 0.0
        try:
            num = float(val)
            if unit == "ms":
                return round(num / 1000.0, 4)
            return round(num, 4)
        except ValueError:
            return 0.0
