# 13. Peers and privacy

## Why peers need rules

A comparison with similar operators is useful, and it is the easiest way to identify one of them. "Businesses like yours in your state earn 31% margin" is fine when the group is large. When the group is three bakeries in one town, it is a description of someone.

## The rules

The peer rules are set in the `peers` primitive in [`spec/primitives.json`](../spec/primitives.json) and checked by the audit.

| Rule | Value in 0.5 | Finding |
| --- | --- | --- |
| Minimum group size | 20 members | E013 |
| Maximum attributes that define a group | 3 | E014 |
| Consent | Every member has consented to be in a comparison group | E015 |

The values are proposals with an evidence status of `proposed`. A larger minimum is safer, and a smaller one is more useful. Testing should set the real values.

## How a record states a peer comparison

```json
"comparator": {"type": "peer_group", "description": "Businesses of your size in your state", "period": "this quarter"},
"peer_group": {"size": 40, "attributes": ["sector", "state", "size band"], "consent": true}
```

A record whose comparator is `peer_group` must carry `peer_group`. Without it, the record is malformed (E001).

## What a group may be defined by

A group is defined by a small number of stated attributes, never by identity. Examples are sector, state and size band. The more attributes, the smaller the group gets, which is why the maximum is low. A group is never defined by a name, an address or any attribute that is unique to one operator.

## Own history first

A reading is set against the operator's own usual before it is set against anyone else. A peer comparison is opened only when the operator's own history is already shown, and the operator can always turn it off.

## What the audit cannot check

The audit checks that a record states a large enough group, with few enough attributes, with consent. It cannot check that the size is true, or that the consent was real. A Level 3 review samples these. See [review and testing](15-review-and-testing.md).

## Operator data

This repository holds no operator data. Examples are invented and marked `"illustrative": true`. Research findings published here are anonymised and shared with participants' consent.
