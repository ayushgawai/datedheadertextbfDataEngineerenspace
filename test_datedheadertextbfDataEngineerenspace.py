"""Tests for datedheadertextbfDataEngineerenspace."""

import pytest
from datedheadertextbfDataEngineerenspace import (
    HeaderEntry,
    HeaderBlock,
    validate_role,
    validate_company,
    validate_date,
    validate_date_range,
    validate_entry,
)


# ── HeaderEntry rendering ────────────────────────────────────────────

class TestHeaderEntry:
    def test_render_latex_basic(self):
        e = HeaderEntry("Data Engineer", "Zscaler", "Jan 2024", "Jul 2025")
        out = e.render_latex()
        assert r"\textbf{Data Engineer}" in out
        assert r"\enspace Zscaler" in out
        assert "Jan 2024 -- Jul 2025" in out
        assert out.startswith(r"\datedheader{")
        assert out.endswith("}")

    def test_as_dict_keys(self):
        e = HeaderEntry("SWE", "Acme", "Jan 2023", "Present")
        d = e.as_dict()
        assert d["role"] == "SWE"
        assert d["company"] == "Acme"
        assert d["start"] == "Jan 2023"
        assert d["end"] == "Present"
        assert "latex" in d


# ── HeaderBlock rendering ────────────────────────────────────────────

class TestHeaderBlock:
    def test_empty_block(self):
        b = HeaderBlock()
        assert b.render_body() == ""
        assert r"\newcommand{\datedheader}" in b.render_macro()

    def test_add_and_render(self):
        b = HeaderBlock()
        b.add("Data Engineer", "Zscaler", "Jan 2024", "Jul 2025")
        out = b.render_full()
        assert r"\textbf{Data Engineer}" in out
        assert r"\enspace Zscaler" in out
        assert "Jan 2024 -- Jul 2025" in out
        assert r"\newcommand{\datedheader}" in out

    def test_multiple_entries(self):
        b = HeaderBlock()
        b.add("Data Engineer", "Zscaler", "Jan 2024", "Jul 2025")
        b.add("Software Engineer", "Google", "Jun 2021", "Dec 2023")
        body = b.render_body()
        assert body.count(r"\datedheader{") == 2


# ── Validation: role ─────────────────────────────────────────────────

class TestValidateRole:
    def test_valid_role(self):
        assert validate_role("Data Engineer") == []

    def test_empty_role(self):
        assert any("empty" in i.lower() for i in validate_role(""))

    def test_whitespace_role(self):
        assert any("empty" in i.lower() for i in validate_role("   "))

    def test_long_role(self):
        assert any("120" in i for i in validate_role("x" * 121))

    def test_special_chars(self):
        issues = validate_role("E & M")
        assert any("LaTeX" in i for i in issues)

    def test_underscore_triggers_escape(self):
        issues = validate_role("my_role")
        assert any("LaTeX" in i for i in issues)

    def test_backslash_triggers_escape(self):
        issues = validate_role(r"path\to")
        assert any("LaTeX" in i for i in issues)


# ── Validation: company ──────────────────────────────────────────────

class TestValidateCompany:
    def test_valid_company(self):
        assert validate_company("Zscaler") == []

    def test_empty_company(self):
        assert any("empty" in i.lower() for i in validate_company(""))

    def test_long_company(self):
        assert any("120" in i for i in validate_company("x" * 121))

    def test_special_chars(self):
        issues = validate_company("A & B Co.")
        assert any("LaTeX" in i for i in issues)


# ── Validation: date ─────────────────────────────────────────────────

class TestValidateDate:
    def test_valid_months(self):
        for m in ["Jan 2024", "Feb 2024", "Dec 2024"]:
            assert validate_date(m) == []

    def test_present(self):
        assert validate_date("Present") == []

    def test_empty_date(self):
        assert any("empty" in i.lower() for i in validate_date(""))

    def test_invalid_format_number(self):
        issues = validate_date("2024")
        assert any("not in" in i.lower() for i in issues)

    def test_invalid_month_name(self):
        issues = validate_date("Jxn 2024")
        assert any("not in" in i.lower() for i in issues)

    def test_two_digit_year_rejected(self):
        issues = validate_date("Jan 24")
        assert any("not in" in i.lower() for i in issues)

    def test_too_long(self):
        assert any("60" in i for i in validate_date("January 2024 " * 10))


# ── Validation: date range ───────────────────────────────────────────

class TestValidateDateRange:
    def test_valid_range(self):
        assert validate_date_range("Jan 2024", "Jul 2025") == []

    def test_same_year(self):
        assert validate_date_range("Jan 2024", "Dec 2024") == []

    def test_reversed_years(self):
        issues = validate_date_range("Jan 2025", "Dec 2024")
        assert any("start" in i.lower() or "before" in i.lower() for i in issues)

    def test_reversed_months_same_year(self):
        issues = validate_date_range("Jun 2024", "Jan 2024")
        assert any("before" in i.lower() for i in issues)

    def test_present_end(self):
        assert validate_date_range("Jan 2024", "Present") == []


# ── validate_entry ───────────────────────────────────────────────────

class TestValidateEntry:
    def test_valid_entry(self):
        e = HeaderEntry("Data Engineer", "Zscaler", "Jan 2024", "Jul 2025")
        assert validate_entry(e) == []

    def test_invalid_entry_aggregates_issues(self):
        e = HeaderEntry("", "", "", "")
        issues = validate_entry(e)
        assert len(issues) >= 4


# ── Integration: realistic blocks ────────────────────────────────────

class TestIntegration:
    def test_full_resume_block(self):
        b = HeaderBlock()
        b.add("Data Engineer", "Zscaler", "Jan 2024", "Jul 2025")
        b.add("Software Engineer", "TechCorp", "Jun 2021", "Dec 2023")
        b.add("Intern", "StartupX", "May 2020", "Aug 2020")
        out = b.render_full()
        assert out.count(r"\datedheader{") == 3
        assert r"\newcommand{\datedheader}" in out
