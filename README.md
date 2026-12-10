# Etymology Kindle

Offline etymology-first lookup dictionaries for Kindle and other e-readers. Initial target: Spanish headwords, French definitions and etymologies, including inflected forms. No jailbreak intended.

## Prior art
- [wiktionary-to-kindle](https://github.com/nyg/wiktionary-to-kindle)
- [dictforge](https://github.com/andgineer/dictforge)
- [Wiktionary-Dictionaries](https://github.com/Vuizur/Wiktionary-Dictionaries)
- [Lemma](https://github.com/open-greek/lemma), a Greek dictionary including etymologies
- [Kindling](https://github.com/open-greek/kindling), our chosen MOBI compiler
- [Historical Spanish etymologies](https://lalengua.es/etimologias/) (licensing must be checked before reuse)

## Build
Python 3.10+, Rust/Cargo and kindling-mobi. Run:
```sh
python3 build.py demo.jsonl --out build/demo
cargo install kindling-mobi --version 0.46.2 --locked
kindling-cli build build/demo/dictionary.opf -o etymology-es-fr-demo.mobi
```
The demo contains five manually written headwords and inflections. Try palabra, palabras, hablaba, habló. Copy the compiled MOBI via USB to documents/dictionaries/ on the Kindle, select the dictionary in Language & Dictionaries or the lookup popup. Send to Kindle does not support dictionary MOBI installation. Kindle Scribe compatibility is not yet verified.

## Full data (experimental)
Download the French Wiktionary JSONL.gz from https://kaikki.org/frwiktionary/rawdata.html and record dump date/checksum. Run build.py with that file and --lang es. Full extraction and compilation have not been tested. Missing etymologies are marked, not invented. Homographs are grouped; inflections need device testing. Future work: form-of resolution, historical spellings, coverage metrics, historical sources with compatible licenses.

Code MIT; original demonstration summaries CC0; data derived from Wiktionnaire CC BY-SA 4.0 with source links and attribution in the dictionary. No personal data or credentials belong in this public repository.
