# Blood Holdings — the spell

**Status:** Cast

## Purpose

The spell reads every ledger object one account owns (account_objects) from a public node, page by page, following the node's markers to the end of the set, and returns the set in a normalized shape with provenance. The spell speaks exactly one method: `account_objects`. The methods change nothing on any ledger. The spell stands on the Communion chain: Blood Gate's policy judges the node, the policy configures the transport, and `pkg/http` carries the read that rides POST.

## The law of this spell

Holdings never signs. Holdings never submits. The spell holds no keys. The spell's requests are reads, and reads are all the spell can express: no code path in this spell builds a transaction, a signature, or a submission.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source adds an Fs read of the policy file, the Clock for the witness line, and Stdio. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Enforced restriction:** three mechanisms bind this spell, and each is named. The Gate judgement runs before the request is built, and a DENY ends the run with no wire contact. The parsed policy becomes the `ClientFetchConfig`, so judge and client read the same document in the same run. The response limit is enforced by `pkg/http` while the body arrives.
- **Stated plainly:** the spell reads only the policy file named in its first argument and queries only the node the policy admits. Those are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## Protocol

Usage: `blood_holdings <policy-file> <account> [limit] [node-url]`. The node defaults to `http://s.altnet.rippletest.net:51234/`, a public XRPL testnet node in its plain-HTTP form. The verdict set stands in the source header of `main.blood`, and the protocol block in README.md shows a real run.

- Exit 0 on a rendered result.
- Exit 1 on a Gate denial, a node error, or a transport failure.
- Exit 2 on a shape, policy, or usage error, before any wire contact.

## The rendering

- The walk follows the marker laws of the blood-xrpl read frame, embedded in this spell and pinned to the package by identical test vectors in both repos: no marker ends the walk; a repeated marker stops it as stuck; fifty pages stop it as stuck.
- A stuck or failed walk renders its error and no partial set. The spell never dresses a partial walk as a whole one.
- The node's account_objects marker is two hashes joined by a comma. The spell's marker check admits printable ASCII with no quote and no backslash — nothing that can break out of the JSON string the marker rides in — and the chapter names the shape.
- The witness ledger_index is the first page's ledger reference: the ledger the walk opened on. The node names it ledger_current_index for an open-ledger answer and ledger_index for a pinned one; the spell reads either.

## Limits

One account and one node per run. The page cap is 50. The page size is 1 to 100, default 10. The response limit is 262144 bytes at the wire. The request timeout is 20 seconds. Plain HTTP only: `pkg/tls` stays unaudited and unused.

## Failure modes

- A denied node earns no wire contact.
- A malformed argument earns no wire contact and no policy judgement.
- A node error renders in the node's own word. The spell never invents a friendlier one.
- An undecodable reply earns `bad_response`. The spell never renders a partial result as if it were whole.

## Proof tier

The headline proof is a **live walk**: the cross-check drives its own independent walker at the same page size against the live node and compares the full ordered set of objects, the total, and the page count. The fixture account holds 44 objects, so the walk is real: at page size 2 the node serves the set across several directory pages. The lab adds the walker's stuck law: a hand-built page whose marker never advances earns walk_stuck and no partial set.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
