<p align="center"><img src="assets/logo.png" alt="Blood Holdings" width="280"></p>

# Blood Holdings

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Holdings speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

The spell reads every ledger object one account owns (account_objects) from a public node, page by page, following the node's markers to the end of the set, and returns the set in a normalized shape with provenance. The spell speaks exactly one method, `account_objects`. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_holdings fixtures/policy-testnet.txt rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT 2
HOLDINGS type=NFTokenPage index=0A90E7CF92B196FD8324F696090EEA233ED13650120166AD000C1E0F
HOLDINGS type=Offer index=0961FCB6593F16B33037E914D43323DA57A28E4BD26371986D9483121DFB53B3
# ... 42 further HOLDINGS rows, elided here; the total line counts them
HOLDINGS_TOTAL objects=44 pages=5
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=795064 retrieved_unix=1798243692 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The headline proof is a **live walk**: the cross-check drives its own independent walker at the same page size against the live node and compares the full ordered set of objects, the total, and the page count. The fixture account holds 44 objects, so the walk is real: at page size 2 the node serves the set across several directory pages. The lab adds the walker's stuck law: a hand-built page whose marker never advances earns walk_stuck and no partial set.

## Caller

`holdings.py` is the independent cross-check. It ports the render to Python and runs the Blood binary against the lab double and against the live testnet node with a non-Blood control.

- `python3 holdings.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **4 of 4**
- Binary: `blood_holdings`, 1,839,872 bytes, native ELF
- Lab run: Blood Mock served the recorded one-page set (4 objects) and the spell walked it in one page; the hand-built looping page earned walk_stuck stop=marker_repeat at page 2 with no partial set printed
- Live run: the spell walked the fixture holder's 44 objects from the live node at page size 2 and at the default page size, matching the independent walker's ordered set, total, and page count exactly
- Cross-check: `holdings.py check` — **AGREE** on all 5 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
