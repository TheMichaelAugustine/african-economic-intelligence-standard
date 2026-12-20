# 9. Roadmap

These are intentions, not commitments. Each version is a public draft that invites review.

| Version | Content |
| --- | --- |
| v0.1 | The primitive register, stressor rules, intelligence record schema, plain-language standard, a reference engine and an audit checker |
| v0.2 | The African Economic Intelligence Standard name. Country profiles and the Nigeria profile. Conformance levels. The personal and business economy boundary |
| **v0.5.1 (this release)** | The Economic-Life Intelligence Standard. All twelve primitives specified. Twenty-four areas across the Personal and Business Economies, with finance at a fifth of them. The Exposure model. Thirty-two recomputable measures, six of them finance. All eight stressors at full detail, with a compound-stressor rule. Peer rules. Evidence statuses. Ghana and Kenya profiles. A language register with French phrase lists as a draft. Review and operator testing protocols. 198 conformance vectors and an implementation guide. **The specification is complete and ready for review. It has not been reviewed.** |
| v0.6 | Independent review and testing. Level 3 reviews of the Personal Economy and the Business Economy by separate reviewers. Operator testing, with results published. Thresholds move from proposed to sourced or tested where the evidence supports it, and are revised where it does not. In-country review of the Nigeria, Ghana and Kenya profiles |
| v0.7 | A second, independent implementation that passes every vector. A native review of French. The first of the planned languages specified |
| v0.8 | Revisions from review and testing. A decision on whether a missing recomputation input (W006) becomes an error. Engine enforcement of the compound-stressor rule across records. More country profiles |
| v1.0 | A stable release of every output, with independent review and a final public report |

## What has to be true for v1.0

These are the gates. They are proposals, and they are open to challenge.

1. Every threshold, limit and window is `tested` or has been removed. None is left `proposed`.
2. Two independent implementations pass every vector.
3. At least two adopters hold a published Level 3 report, and the reviewers cover both economies.
4. Each country profile has had an in-country review.
5. English and at least two other languages are `specified`.
6. Operator testing has been published and the plain-language rules have been revised from it.
7. There is a final public report, including what did not work.

## Open questions

Open questions are tracked in the issues. The main ones for the next version are:

- Are the minimum group size of 20 and the maximum of 3 attributes right?
- Should a stressor window depend on the operator's sector?
- Is the allowed binding of each area to its primitives complete, and is it too generous anywhere?
- How should informal and cash-based operators, whose records are thin, be represented without inventing data?
- Which languages should come first after French?
