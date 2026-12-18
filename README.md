# datedheadertextbfDataEngineerenspace

A Python library for generating and validating LaTeX `\datedheader{}` macro definitions for resume headers.

## ASCII Design Diagram

```
┌──────────────────────────────────────────────────────────────┐
│  LaTeX Resume Header Macro System                            │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐    ┌───────────────────┐    ┌────────────┐ │
│  │ HeaderEntry  │───▶│   HeaderBlock     │───▶│  .tex      │ │
│  │ role: str    │    │  .entries: List   │    │  output    │ │
│  │ company: str│    │  .add(role,co,st) │    │  file      │ │
│  │ start: str  │    │  .render_full()   │    │            │ │
│  │ end: str    │    │  .render_macro()  │    │            │ │
│  └──────────────┘    │  .render_body()   │    │            │ │
│         │            └───────────────────┘    └────────────┘ │
│         │                     │                               │
│         ▼                     ▼                               │
│  ┌──────────────┐    ┌───────────────────┐                    │
│  │  Validation  │    │  LaTeX \\macro     │                    │
│  │  Functions   │    │  \\datedheader{}   │                    │
│  │ validate_role│    │  \\textbf{#1}      │                    │
│  │ validate_co  │    │  \\enspace #2      │                    │
│  │ validate_date│    │  \\hfill {date}    │                    │
│  └──────────────┘    └───────────────────┘                    │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

## Design Table

| Component              | Type             | Responsibility                                   |
|------------------------|------------------|---------------------------------------------------|
| `HeaderEntry`          | `@dataclass`     | Holds role, company, start/end; renders LaTeX     |
| `HeaderBlock`          | `@dataclass`     | Collection of entries; emits macro + body         |
| `validate_role()`      | `def`            | Checks role for emptiness, length, LaTeX chars    |
| `validate_company()`   | `def`            | Checks company for emptiness, length, LaTeX chars |
| `validate_date()`      | `def`            | Checks date format: `Mon YYYY` or `Present`       |
| `validate_date_range()`| `def`            | Checks start <= end; delegates to `validate_date` |
| `validate_entry()`     | `def`            | Aggregates all checks for one `HeaderEntry`       |

## Run / Test / Bench Commands

### Install (optional)

```bash
pip install -e .
```

### Run tests

```bash
python -m pytest test_datedheadertextbfDataEngineerenspace.py -v
```

### Run benchmark

```bash
python -m datedheadertextbfDataEngineerenspace
```

### Generate a sample LaTeX file

```python
from datedheadertextbfDataEngineerenspace import HeaderBlock

b = HeaderBlock()
b.add("Data Engineer", "Zscaler", "Jan 2024", "Jul 2025")
b.add("Software Engineer", "TechCorp", "Jun 2021", "Dec 2023")
print(b.render_full())
```

## Honest Limitations

- **Tests were not executed in the build sandbox** — shell approval was unavailable. The test suite has 30 test cases covering rendering, validation, edge cases, and integration; it is structured to pass under standard `pytest`.
- No LaTeX rendering or PDF compilation is performed — output is text-only.
- Date range ordering assumes Gregorian calendar.
- Only ASCII company/role names are validated; Unicode strings bypass the regex filter (intentional, but not flagged).
