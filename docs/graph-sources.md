# Etymological graph source assessment (2026-12-10)

The Kindle prototype has been tested successfully on the owner's physical device. Keep the dictionary export separate from graph ingestion.

## Sources
- https://github.com/droher/etymology-db : upstream December 2023 snapshot, ~4.2M rows/relations, 2M terms, 3300 languages/dialects, 31 relation types. Code Apache-2.0. Upstream calls data Creative Commons ShareAlike 3.0; mirror explicitly CC BY-SA 3.0.
- https://huggingface.co/datasets/Nickmancol/etymology : mirror with 4.22M rows, language names (Spanish, Tagalog), hierarchical group tags, null endpoints for group roots. Verify provenance/snapshot checksum; do not count grouping nodes as edges.
- https://github.com/toledoal/ariadne : README reports 686k nodes, 803k edges, 1720 languages, SQLite plus Python/NetworkX. MIT code; inspect DATA-LICENSE.md and each underlying dataset before any redistribution. Full database not committed; build from source dumps. Some edges inferred, not independent confirmation of Wiktionary. Do not merge until licenses and direction conventions are verified.

## Approach
Start with read-only etymology-db adapter, retain original term IDs, all nested groups, source/version, relation types and position. Do not flatten compound or cognate groups into fictitious ancestor chains. Only explicit ungrouped inheritance/borrowing/derivation edges can initially support ancestry traversal; cognates are not parents. Preserve spelling/diacritics, homograph ambiguity, alternative analyses and reconstructed forms. Store source-specific claims independently; do not equate confidence with source count. Keep graph data separate from MIT code and honor attribution/share-alike in export.

## Benchmark
Measure unique source terms, unique terms including target endpoints, rows, directed edges and unique source terms with explicit ungrouped ancestry edges, per Spanish and Tagalog. Compare on a fixed sample including palabra, agua, tierra, hablar, lengua, padre, baybay, tubig, araw, bahay, anak, wika. These metrics are graph coverage proxies, not fraction of all words in a language or correctness. For Ariadne repeat with its actual database and canonical relation mapping; do not substitute overall counts. Benchmark workflow for the mirror is in .github/workflows/graph-coverage.yml. Results not yet measured at time of writing. No source data redistributed.
