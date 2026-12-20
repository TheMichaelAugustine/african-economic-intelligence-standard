# 15. Review and testing

The standard asks for two kinds of outside check: an independent review of an adopter's output (Level 3), and testing of the standard itself with real operators. This page sets out both, so that the words mean the same thing wherever they are used. v0.5 defines the protocols. It does not contain any results, and none has been done yet.

## Part A: the Level 3 review

### Who may review

A reviewer is independent when all of these are true.

- They are not employed by the adopter or the maintainer's company.
- They do not hold shares or options in either.
- They are not paid a fee that depends on the outcome.
- They are not a close relative of anyone who built what is reviewed.
- They have not written the output under review.

A reviewer states their interests in the report. Each release names its reviewers with their consent.

### What the reviewer does

1. **Draws a sample.** At least 100 records, or all of them if there are fewer. The sample covers both economies where the adopter serves both, at least six primitives and at least three stressors, and includes paused records.
2. **Runs the audit** and records the findings and the conformance level it reaches.
3. **Works out 20 records by hand.** For each, they recompute the real figure, the measures and, where a stressor is stated, the trigger rule from the inputs the record carries.
4. **Checks three exposures** against the operator's own records, to see that the basis is true.
5. **Checks every peer group in the sample** for size, attributes and consent evidence.
6. **Reads the text of 30 records** for causes, advice and predictions the phrase lists would miss.
7. **Checks the sources.** Each source in the sample has a register entry, a licence status and a date, and no stale reading is shown as current.
8. **Writes the report.**

### What the report contains

| Section | Content |
| --- | --- |
| Reviewer and interests | Name, role and every interest in the adopter or the maintainer's company |
| Scope | The version of the standard, the adopter, the dates and the size and makeup of the sample |
| Method | What was done, and what was not |
| Findings | The audit result, the hand recomputation, the exposure checks, the peer checks, the text reading and the source check, each with counts |
| Disagreements | Where the reviewer and the adopter disagree, and the reasons of each |
| Conclusion | Whether the sample supports a Level 3 claim, and what it does not show |

The report is published at a link. A claim of Level 3 names the version, the adopter, the date and that link.

### How long a claim lasts

A Level 3 claim lasts 12 months, or until the standard's minor version changes, whichever comes first.

### What the review does not show

A Level 3 review shows that a sample followed the standard's rules. It does not show that every record did, that the figures are right, or that the adopter's product is good.

## Part B: testing with operators

The plain-language standard, the thresholds and the stressor rules are proposals until operators have used them. This is the protocol for testing them.

### Who takes part

At least 12 operators, with at least 4 of them in each economy. They vary in sector, city, age and how they use technology, and at least a third have little formal education in finance. Participation is voluntary, consent is written, and participants may leave at any time. Their data is never published, and results are anonymised. Participants are thanked, and any payment is fixed in advance and does not depend on their answers.

### The tasks

For each operator, the tester shows a set of records and asks:

1. **Restate it.** "In your own words, what does this say?" The test is whether the operator's restatement matches what the record says.
2. **Find the cause.** "Does this say why it happened?" The test is whether the operator correctly sees a cause claimed when the rule was met, and not claimed when it was not.
3. **Find the advice.** "Does this tell you what to do?" The test is whether the operator sees no instruction in a record that gives none.
4. **Find the number.** "How much, and compared with what?" The test is whether the operator can name the figure and its comparator.
5. **Say what is missing.** "Is there anything here you would want to know that it does not say?"

### What counts as a pass

These pass marks are proposals. A reading passes when at least 80% of operators restate it correctly, and a record type passes when at least 80% of its readings pass. A reading that fails is rewritten and tested again with different operators.

### The result

The result is published in the repository: how many operators took part, which readings passed and failed, what was changed, and which values moved from `proposed` to `tested` or back. Where operators misread something the audit passed, that is a finding about the audit, and it is published.

### Languages

Operator testing in a language is also what lets a language become `specified`, together with a native speaker's review. See [languages](14-languages.md).

## Where results go

Results are added under `docs/reviews/` for Level 3 reports and `docs/testing/` for operator testing. In v0.5 each folder holds only a note saying there are no entries yet. A release note that mentions a result links to it.
