# Governance

This is a v0.5.1 proposal. The maintainer will confirm these rules in writing before v1.0.

## Maintainer

Michael Augustine maintains the repository. He is also the founder of Juliana Systems Limited, which applies this approach in a commercial product. That interest is stated here so that reviewers can weigh it.

## Rules

- **Open work.** The specifications, schemas, reference engine and audit checker are published under open licences and are free to use. No account, subscription or product purchase is needed.
- **Public changes.** Every change goes through a public pull request and is recorded in the [changelog](CHANGELOG.md).
- **Outside review.** Each release is reviewed by people who do not work for Juliana Systems Limited. Reviewers are named in the release notes, with their consent.
- **No vendor veto.** After v1.0, no single company, including Juliana Systems Limited, has a veto over the published text.
- **Disagreement is visible.** Where a reviewer and the maintainer disagree, the disagreement and the decision are recorded in the issue.
- **Data.** This repository holds no operator data. Research findings published here are anonymised and shared with participants' consent.

## What 0.5 says about itself

- **Finance is one part of the whole.** The standard describes the whole of an operator's economic life: costs, work, trade, assets, people, infrastructure and money. Every measure and every area says whether it counts as finance, and the tests fail if finance is more than a quarter of the measures, of the areas, of the passing measure vectors or of the good examples. Money is two of the twelve primitives. A change that would break this rule needs a public reason in the pull request.

- **Review has not happened.** v0.5 is complete and ready for review. No independent reviewer has reviewed it, and no operator has tested it. The protocols for both are in [review and testing](docs/15-review-and-testing.md). Results will be published in `docs/reviews/` and `docs/testing/`.
- **Evidence status.** Every threshold, limit and window is marked proposed. A value is marked tested only after a result is published.
- **The Exposure model.** The standard defines how an exposure is stated and audited. It publishes no calibrated weights, learned effects or models of effect. The maintainer's company keeps its own calibrations private. That is stated here so that reviewers can weigh it, and it does not give the company any say over the published text.
- **Countries and languages.** A country profile or a language is not marked reviewed or specified until a person from outside the maintainer's company has reviewed it and the review is recorded.
