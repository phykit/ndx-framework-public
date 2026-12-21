# Provenance of this public repository

This repository is a public copy of a private research repository kept by the author. The private original is retained unchanged as the dated audit trail; this copy was produced from it on 21 December 2026 by rewriting its history with `git filter-repo`. Every commit, date and message is preserved; the commit hashes differ because file contents differ.

## What was removed or changed, and why

1. **Vendor market data** (`data/raw/`, and the per-day derived files `data/lega_daily.csv` and `data/legb_cycles.csv`, which contain vendor values) were removed from every commit. Their sources (Yahoo Finance, Cboe, Nasdaq, FRED series copyrighted by Cboe and Nasdaq, and the DoltHub options database) do not grant a right to redistribute. The pipeline fetches the same series from the same sources (`ndx/data.py`), and the daily job now keeps them in the GitHub Actions cache rather than in git. Everything computed from them (`reports/`, `state/`, `docs/TRIAL_LOG.csv`) is retained.
2. **Personal tax passages.** Two passages in `docs/PRIOR_ART.md` and `docs/PROFITABLE_MODEL_BUILDING.md` analysed the tax position of the author specifically. They were replaced, in every commit, by a jurisdiction-neutral sentence; the instrument-choice reasoning and its sources are kept.
3. **One sentence of `docs/DECISIONS.md`** (row of 21 December 2026) describing the author's account size was replaced by the equivalent statement that the account-size condition of section 8 (ii) is met.
4. **One commit's author email** (a local machine address) was mapped to the author's GitHub no-reply address.

No rule, parameter, result, report, decision row or date was changed. The registration documents are as committed.

## Commit hashes cited in the documents

The documents cite commits by their hashes in the original repository. `docs/COMMIT_MAP.tsv` maps every original commit to its counterpart here. The ones cited most often:

| Cited as | Meaning | Commit here |
|---|---|---|
| `104268c` | Registration 1 (`docs/PREREGISTRATION.md`) | `5c06ff3` |
| `70df948` | First real-data run (grid v1) | `bcf12be` |
| `a029c72` | Run of record, grid v2, full data | `8336769` |
| `a3d0bcd` | Leg B first results | `32298fd` |
| `858fa16` | Run of 21 December 2026 (first CUSUM reading) | `b41f099` |
| `d3dde8c` | Decisions of 21 December 2026 | `b9569eb` |
| `697eaac` | Article draft v2 | `1bbc2e6` |

## Verifying the record

The claim that matters is that each registration was committed before the results it governs. In this copy, the order and dates of commits are preserved and can be read from `git log`. Git dates are set by the committer and are not by themselves proof of time; the original private repository, whose commits were pushed to GitHub as they were made, is available to reviewers on request for comparison against `docs/COMMIT_MAP.tsv`.
