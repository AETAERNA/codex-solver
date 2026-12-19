# Codex Solver

Transparent, rigorous framework for attacking unsolved historical ciphers, codexes, and undeciphered scripts (Beale Ciphers 1 & 3, Voynich Manuscript, Linear A, Rongorongo, etc.) using classical cryptanalysis + modern computational/statistical/AI techniques.

## Core Principles

- **Full transparency and audit trail**: Every hypothesis, test, key candidate, scoring method, and result is logged with timestamps, parameters, and evidence. No black-box "AI solved it" claims. Human interaction and judgment remain central for interpretation.
- **Reproducibility**: Open code, data sources cited, methods documented so others can verify or extend.
- **Honest priors**: We start from established facts and published rigorous analyses (e.g., Cipher 2 is a real Declaration of Independence book cipher; Ciphers 1 and 3 show strong statistical evidence of being constructed without underlying plaintext — see Hsieh 2026, Gillogly 1980, Wase 2020, Fitzgerald 2024).
- **Hybrid methods**: Classical (frequency analysis, Index of Coincidence, chi-squared, Benford's law, book-cipher key search) + modern (language model scoring of candidate plaintexts, genetic algorithms, statistical anomaly detection).
- **Human-in-the-loop**: System proposes ranked candidates and explains *why* and *how*; humans decide next steps, interpret ambiguous results, and provide domain knowledge.

## Current Status of Key Targets

### Beale Ciphers (1885 pamphlet)
- **Cipher 2**: Solved. First-letter book cipher using (a slightly imperfect numbering of) the Declaration of Independence. Produces coherent English describing the alleged treasure contents.
- **Ciphers 1 & 3**: Unsolved after 140+ years. Modern reproducible analyses (Hsieh, Cryptologia 2026) assign ~99% and ~88-92% posterior probability of being hoaxes (numbers deliberately constructed from the Declaration or similar to look like ciphers, producing Gillogly alphabetic runs, etc.). Exhaustive searches of thousands of period texts as keys have failed. Residual uncertainty exists for highly exotic methods or undiscovered local key texts, but the evidence strongly favors no recoverable plaintext.

Other targets (Voynich, Linear A, etc.) remain open; this framework is designed to be extensible to them.

## Architecture

- `src/`: Core Python modules for decoding, scoring, statistical tests, and logging.
- `data/`: Ciphertexts, candidate keys, reference texts (sourced and versioned).
- `logs/`: Timestamped experiment records (JSON + human-readable summaries) forming the paper trail.
- `docs/`: Detailed methodology, citations, and findings.

## Getting Started

```bash
pip install -r requirements.txt
python -m src.beale_decoder --cipher 2 --key doi
```

## Evidence Trail Example

Every run produces a log entry with:
- Timestamp and experiment ID
- Hypothesis tested
- Methods and parameters used
- Input data hashes/versions
- Quantitative scores (IoC, chi-squared, n-gram log-prob, English word match %)
- Qualitative notes and human review status
- Links to raw output

This creates a hardcore, auditable memory of the research process.

## Connectors & Tools

Designed to integrate with available services (GitHub for versioning this repo, Notion/Drive for collaborative notes, etc.) and classical libraries. All methods are open and inspectable.

Contributions and independent verification welcome. Goal is the absolute best transparent system that can systematically knock down or confirm hypotheses.
