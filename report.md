# Postfiatd node-store corruption and recovery assessment

Pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[source]/[modelled] labels.

## Inventory [source]

| Element | Evidence |
|---|---|
| NodeObject: type + hash + blob, half-SHA512 id | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/nodestore/NodeObject.h#L41-L42 |
| No hash-vs-data check at construction | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/nodestore/NodeObject.h#L46 |
| NuDB backend in factory | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/nodestore/Factory.h#L29 |
| Backend factory entry point | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/nodestore/Manager.h#L61 |

## Harness [modelled]

SHA-256 keyed store (source: half-SHA512): round-trip, bit-flip
corruption detected, missing node, truncated record detected,
shrunk-manifest abort, manifest-tamper abort, full digests.

## Findings

1. **MEDIUM** [source] NodeObject construction does not verify
   hash matches data; every caller/read path must verify or
   corruption propagates silently (NodeObject.h#L46).
2. **LOW** [modelled] Hash-keyed storage makes corruption
   detectable and re-fetchable from peers by hash; recovery
   depends on peer availability.
3. **LOW** [modelled] Truncation and bit-flips are equally
   detected by full-hash verification; partial checks would miss.

Remediation: verify hash on every read path, scrub/verify node
store periodically, alert on corrupt-node reads.

Claim index: inventory→permalinks, cases→evidence/harness.log,
digests→evidence/SHA256SUMS verified in CI before regeneration.
