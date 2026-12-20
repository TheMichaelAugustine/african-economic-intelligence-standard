# 14. Languages

## Why language matters to the audit

Three of the audit's checks look at the words of a record: the text names a cause only when a rule was met (E003), it does not give advice (W001) and it does not predict (W004). Those checks depend on the language the text is written in. A phrase list for English finds nothing in Swahili. If the audit pretended otherwise, it would report a clean record that it had not read.

## How it works

A record names its language in `language`. The default is `en`. The audit runs the three text checks with that language's phrase lists. For a language that is registered but has no phrase lists, the audit reports **W008** and does not claim to have checked the text. For a language that is not registered, the record is malformed (E001).

## The register

| Id | Language | Status | Phrase lists | Native review | Note |
| --- | --- | --- | --- | --- | --- |
| en | English | specified | Yes | not applicable | The reference language of the standard. |
| fr | French | draft | Yes | pending | Phrase lists written for review. Needed for francophone adopters. |
| sw | Swahili | planned | No | pending | For East Africa. Phrase lists not yet written. |
| pcm | Nigerian Pidgin | planned | No | pending | Widely understood across Nigeria. Needs a native review of its causal and advice forms. |
| yo | Yoruba | planned | No | pending | Phrase lists not yet written. |
| ha | Hausa | planned | No | pending | Phrase lists not yet written. |
| ig | Igbo | planned | No | pending | Phrase lists not yet written. |
| tw | Twi | planned | No | pending | For Ghana. Phrase lists not yet written. |
| gaa | Ga | planned | No | pending | For Ghana. Phrase lists not yet written. |

The register is [`spec/languages.json`](../spec/languages.json).

## When a language counts as specified

A language is `specified` when:

1. its phrase lists for E003, W001 and W004 are written;
2. its plain-language examples are written; and
3. a native speaker who is not the author has reviewed both and the review is recorded.

English is the reference language. No other language is specified yet. French has phrase lists and is marked `draft` because no native review has been recorded. A test in the repository fails if any language other than English is marked `specified`.

## Adding a language

1. Add the language to `spec/languages.json` as `planned`.
2. Write the phrase lists under `patterns` in `spec/rules.json` for E003, W001 and W004, and set `phrase_lists` to true. The phrases are regular expressions, matched case-insensitively and on word boundaries.
3. Write the three-part plain-language example for the language.
4. Add conformance vectors for a clean record, and for each check.
5. Ask a native speaker to review and record it. Only then move the status to `specified`.

## Honest limits

The phrase lists are a first screen, not a reading of meaning. A fluent writer can name a cause or give advice without using any listed phrase. The standard says so, and the Level 3 review reads a sample of text by hand. Languages where one word does the work of many English phrases, or where the grammar is not word-based in the way the screen assumes, will need a different method, and the register leaves room for one.
