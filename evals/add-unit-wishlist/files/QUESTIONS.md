# Questions for the owner

## Q1. How is the money rule checked?

Money is whole satang, formatted only at the edge (ADR in docs/adr). No check enforces it yet.

- Options: a lint rule against float arithmetic on `*Satang` fields; a short test over the source; leave it to review.
- Recommendation: a short test over the source, no new dependency.
