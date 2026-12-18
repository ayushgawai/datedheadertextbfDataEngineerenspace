"""datedheadertextbfDataEngineerenspace — LaTeX \datedheader{} macro generator.

Generates and validates \\datedheader{} macro definitions for LaTeX resumes.
The macro takes two arguments: a bold role title (with \\textbf) and a date range.

Example:
    \\datedheader{\\textbf{Data Engineer} \\enspace Zscaler}{Jan 2024 -- Jul 2025}
"""

__version__ = "1.0.0"

import re
import textwrap
from dataclasses import dataclass, field
from typing import List


@dataclass
class HeaderEntry:
    """One dated header entry."""
    role: str
    company: str
    start: str
    end: str

    def render_latex(self) -> str:
        return (
            f"\\datedheader{{"
            f"\\textbf{{{self.role}}} \\enspace {self.company}"
            f"}}{{{self.start} -- {self.end}}}"
        )

    def as_dict(self) -> dict:
        return {
            "role": self.role,
            "company": self.company,
            "start": self.start,
            "end": self.end,
            "latex": self.render_latex(),
        }


@dataclass
class HeaderBlock:
    """A block of dated headers for a LaTeX document."""
    entries: List[HeaderEntry] = field(default_factory=list)

    def add(self, role: str, company: str, start: str, end: str) -> None:
        self.entries.append(HeaderEntry(role, company, start, end))

    def render_macro(self) -> str:
        """Emit the \\newcommand definition for \\datedheader."""
        macro = (
            "\\newcommand{\\datedheader}[2]{%\n"
            "  \\noindent\\textbf{#1} \\hfill {#2}%\n"
            "  \\par\\vspace{2pt}%\n"
            "}\n"
        )
        return macro

    def render_body(self) -> str:
        """Render all header entries as LaTeX lines."""
        lines = []
        for e in self.entries:
            lines.append(e.render_latex())
        return "\n".join(lines)

    def render_full(self) -> str:
        return self.render_macro() + "\n" + self.render_body()


def validate_role(role: str) -> List[str]:
    """Validate a role string.  Returns a list of issues (empty if valid)."""
    issues = []
    if not role or not role.strip():
        issues.append("Role must not be empty.")
    if len(role) > 120:
        issues.append("Role exceeds 120 characters.")
    if re.search(r"[\\{}&%$#_~^]", role):
        issues.append("Role contains unescaped LaTeX special characters.")
    return issues


def validate_company(company: str) -> List[str]:
    """Validate a company string."""
    issues = []
    if not company or not company.strip():
        issues.append("Company must not be empty.")
    if len(company) > 120:
        issues.append("Company exceeds 120 characters.")
    if re.search(r"[\\{}&%$#_~^]", company):
        issues.append("Company contains unescaped LaTeX special characters.")
    return issues


def validate_date(date_str: str) -> List[str]:
    """Validate a date string like 'Jan 2024' or 'Present'."""
    issues = []
    if not date_str or not date_str.strip():
        issues.append("Date must not be empty.")
        return issues
    date_str = date_str.strip()
    if len(date_str) > 60:
        issues.append("Date exceeds 60 characters.")
    month_re = re.compile(
        r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}$"
    )
    if date_str != "Present" and not month_re.match(date_str):
        issues.append(
            f"Date '{date_str}' is not in 'Mon YYYY' format or 'Present'."
        )
    return issues


def validate_date_range(start: str, end: str) -> List[str]:
    """Validate a date range."""
    issues = validate_date(start) + validate_date(end)
    month_re = re.compile(
        r"^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}$"
    )
    if month_re.match(start.strip()) and month_re.match(end.strip()):
        sy = int(start.split()[1])
        ey = int(end.split()[1])
        if ey < sy:
            issues.append("End year is before start year.")
        elif ey == sy:
            sm = ["Jan","Feb","Mar","Apr","May","Jun",
                  "Jul","Aug","Sep","Oct","Nov","Dec"].index(start.split()[0])
            em = ["Jan","Feb","Mar","Apr","May","Jun",
                  "Jul","Aug","Sep","Oct","Nov","Dec"].index(end.split()[0])
            if em < sm:
                issues.append("End month is before start month in the same year.")
    return issues


def validate_entry(entry: HeaderEntry) -> List[str]:
    return (
        validate_role(entry.role)
        + validate_company(entry.company)
        + validate_date_range(entry.start, entry.end)
    )


def run_benchmark(entries_per_block: int = 100, num_blocks: int = 10) -> dict:
    """Benchmark: time rendering N blocks of M entries each."""
    import time

    blocks = [HeaderBlock() for _ in range(num_blocks)]
    for block in blocks:
        for i in range(entries_per_block):
            block.add(
                f"Software Engineer {i}",
                f"Company{i % 50}",
                f"Jan {2020 + i % 10}",
                "Jul 2025",
            )

    start = time.perf_counter()
    outputs = [b.render_full() for b in blocks]
    elapsed = time.perf_counter() - start

    total_entries = entries_per_block * num_blocks
    total_chars = sum(len(o) for o in outputs)
    return {
        "entries_rendered": total_entries,
        "total_chars": total_chars,
        "elapsed_sec": round(elapsed, 4),
        "entries_per_sec": round(total_entries / elapsed, 2),
        "chars_per_sec": round(total_chars / elapsed, 2),
    }


if __name__ == "__main__":
    print("datedheadertextbfDataEngineerenspace — benchmark")
    print("=" * 50)
    result = run_benchmark(entries_per_block=100, num_blocks=10)
    for k, v in result.items():
        print(f"  {k}: {v}")
    print()
    print("Sample output (1 entry):")
    b = HeaderBlock()
    b.add("Data Engineer", "Zscaler", "Jan 2024", "Jul 2025")
    print(b.render_full())
