# Student Learning Behaviour Analysis

What factors are associated with students' **engagement** and **understanding** while they learn?
This project turns tutoring-session observations into evidence-based insights and into
plain-English reports that tutors and parents can actually use.

> **Note:** `data/sample_sessions.csv` is **synthetic (simulated)** data so the project runs out of the box.
> Replace it with your own session data (same columns, see `docs/data_dictionary.md`) to analyse real learners.

## Hypotheses tested
| ID | Question | Method |
|---|---|---|
| H1 | Does breaking a concept into smaller steps improve comprehension? | Welch t-test |
| H2 | Are confident students more willing to ask questions? | Spearman correlation |
| H3 | How does practice time relate to performance? | Pearson correlation + regression |
| H4 | Does immediate feedback help students spot mistakes? | Mann-Whitney U |

Plus a correlation heatmap and a combined regression showing which factors matter most.

## Quick start
```bash
git clone https://github.com/<your-username>/student-learning-behaviour-analysis.git
cd student-learning-behaviour-analysis
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_all.py
```

## What you get
- `outputs/findings.md`: readable summary of every hypothesis
- `outputs/results_summary.csv`: statistics table
- `outputs/figures/`: charts
- `outputs/parent_reports/S001_report.pdf` ...: one-page report per student (git-ignored for privacy)

## Using your own data
1. Copy your sessions into a CSV with the columns in `docs/data_dictionary.md`
2. Use **anonymous IDs** (S001, S002...). Never real names.
3. Save it as `data/real_sessions.csv` (git-ignored) and run `python run_all.py --data data/real_sessions.csv`

## Project structure
```
data/            sample_sessions.csv (synthetic)
src/             generate_sample_data.py, analysis.py, parent_reports.py
docs/            hypotheses.md, data_dictionary.md
outputs/         charts, findings, reports (generated)
run_all.py       runs everything
```

## Limitations (please read)
- Results show **association, not proof of cause**. Students who practise more may also be more motivated.
- Small samples give unstable results. Treat findings as clues to test further.
- The included data is simulated, so its findings only demonstrate the method.
- Tutor-rated measures (engagement, difficulty) involve personal judgement.

## Privacy
Never upload real student names, photos or identifiable data to a public repository.
Share reports with a child's own parent or guardian only.

## License
MIT. See `LICENSE`.
