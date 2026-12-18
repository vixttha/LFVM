# LFVM Phase 0 catalog reconciliation

Scope: planning records only. No workbook, spreadsheet import, work assignments, provider calls, release or main merge. Preserve the 18 original idea and 40 original feature identities, titles, summaries and statuses. The 10 new ideas and 24 new features have separate responsibilities; all are unimplemented. The existing [adoption repair](https://github.com/vixttha/LFVM/actions/runs/50400809788) is package-validation evidence only. Record evidence links establish context, not production readiness.

## Boundaries

- The pre-build gate does not create or accept a workbook. The blank template must be authorized and accepted at exact artifact bytes before any population. The 54 historical offers are source records to reconcile, not a populated dataset.
- Public data uses accepted spreadsheet editions only. Private entitlement, usage, reservations and execution history never enter public exports. No credential is part of the catalog.
- Workload fit, eligibility, measured reliability, billing risk and verified zero cost are independent. The design does not authorize automated execution. Community intake remains deferred until moderation and rights controls exist.
- VIB is not a prerequisite or an active tool. The library and the template keep separate gates.

## Planning prerequisites

Provenistem .32 has no native feature-dependency field. This table captures LFVM’s planning relationships without changing the installed engine or its schema. A prerequisite means the downstream feature must not be accepted before the referenced capability or gate, not permission to start implementation. Idea links are kept in the canonical JSON records.

| Feature | Prerequisites |
| --- | --- |
| [FEAT-000001](features/records/FEAT-000001.json) | None recorded |
| [FEAT-000002](features/records/FEAT-000002.json) | [FEAT-000001](features/records/FEAT-000001.json) |
| [FEAT-000003](features/records/FEAT-000003.json) | [FEAT-000002](features/records/FEAT-000002.json) |
| [FEAT-000004](features/records/FEAT-000004.json) | [FEAT-000003](features/records/FEAT-000003.json) |
| [FEAT-000005](features/records/FEAT-000005.json) | [FEAT-000003](features/records/FEAT-000003.json), [FEAT-000009](features/records/FEAT-000009.json) |
| [FEAT-000006](features/records/FEAT-000006.json) | [FEAT-000004](features/records/FEAT-000004.json) |
| [FEAT-000007](features/records/FEAT-000007.json) | [FEAT-000004](features/records/FEAT-000004.json), [FEAT-000009](features/records/FEAT-000009.json) |
| [FEAT-000008](features/records/FEAT-000008.json) | [FEAT-000004](features/records/FEAT-000004.json), [FEAT-000006](features/records/FEAT-000006.json) |
| [FEAT-000009](features/records/FEAT-000009.json) | [FEAT-000004](features/records/FEAT-000004.json) |
| [FEAT-000010](features/records/FEAT-000010.json) | [FEAT-000005](features/records/FEAT-000005.json), [FEAT-000009](features/records/FEAT-000009.json) |
| [FEAT-000011](features/records/FEAT-000011.json) | [FEAT-000010](features/records/FEAT-000010.json), [FEAT-000014](features/records/FEAT-000014.json) |
| [FEAT-000012](features/records/FEAT-000012.json) | [FEAT-000009](features/records/FEAT-000009.json) |
| [FEAT-000013](features/records/FEAT-000013.json) | [FEAT-000009](features/records/FEAT-000009.json) |
| [FEAT-000014](features/records/FEAT-000014.json) | [FEAT-000009](features/records/FEAT-000009.json) |
| [FEAT-000015](features/records/FEAT-000015.json) | [FEAT-000009](features/records/FEAT-000009.json), [FEAT-000013](features/records/FEAT-000013.json), [FEAT-000014](features/records/FEAT-000014.json), [FEAT-000062](features/records/FEAT-000062.json) |
| [FEAT-000016](features/records/FEAT-000016.json) | [FEAT-000003](features/records/FEAT-000003.json) |
| [FEAT-000017](features/records/FEAT-000017.json) | [FEAT-000003](features/records/FEAT-000003.json) |
| [FEAT-000018](features/records/FEAT-000018.json) | [FEAT-000005](features/records/FEAT-000005.json) |
| [FEAT-000019](features/records/FEAT-000019.json) | [FEAT-000004](features/records/FEAT-000004.json), [FEAT-000018](features/records/FEAT-000018.json) |
| [FEAT-000020](features/records/FEAT-000020.json) | [FEAT-000018](features/records/FEAT-000018.json) |
| [FEAT-000021](features/records/FEAT-000021.json) | [FEAT-000018](features/records/FEAT-000018.json) |
| [FEAT-000022](features/records/FEAT-000022.json) | [FEAT-000016](features/records/FEAT-000016.json), [FEAT-000017](features/records/FEAT-000017.json) |
| [FEAT-000023](features/records/FEAT-000023.json) | [FEAT-000022](features/records/FEAT-000022.json) |
| [FEAT-000024](features/records/FEAT-000024.json) | [FEAT-000015](features/records/FEAT-000015.json), [FEAT-000050](features/records/FEAT-000050.json) |
| [FEAT-000025](features/records/FEAT-000025.json) | [FEAT-000024](features/records/FEAT-000024.json) |
| [FEAT-000026](features/records/FEAT-000026.json) | [FEAT-000025](features/records/FEAT-000025.json) |
| [FEAT-000027](features/records/FEAT-000027.json) | [FEAT-000026](features/records/FEAT-000026.json) |
| [FEAT-000028](features/records/FEAT-000028.json) | [FEAT-000026](features/records/FEAT-000026.json), [FEAT-000027](features/records/FEAT-000027.json) |
| [FEAT-000029](features/records/FEAT-000029.json) | [FEAT-000009](features/records/FEAT-000009.json), [FEAT-000026](features/records/FEAT-000026.json) |
| [FEAT-000030](features/records/FEAT-000030.json) | [FEAT-000014](features/records/FEAT-000014.json), [FEAT-000026](features/records/FEAT-000026.json) |
| [FEAT-000031](features/records/FEAT-000031.json) | [FEAT-000011](features/records/FEAT-000011.json), [FEAT-000022](features/records/FEAT-000022.json), [FEAT-000027](features/records/FEAT-000027.json), [FEAT-000042](features/records/FEAT-000042.json) |
| [FEAT-000032](features/records/FEAT-000032.json) | [FEAT-000019](features/records/FEAT-000019.json), [FEAT-000037](features/records/FEAT-000037.json) |
| [FEAT-000033](features/records/FEAT-000033.json) | [FEAT-000019](features/records/FEAT-000019.json), [FEAT-000020](features/records/FEAT-000020.json), [FEAT-000021](features/records/FEAT-000021.json), [FEAT-000032](features/records/FEAT-000032.json) |
| [FEAT-000034](features/records/FEAT-000034.json) | [FEAT-000020](features/records/FEAT-000020.json) |
| [FEAT-000035](features/records/FEAT-000035.json) | [FEAT-000032](features/records/FEAT-000032.json), [FEAT-000033](features/records/FEAT-000033.json) |
| [FEAT-000036](features/records/FEAT-000036.json) | [FEAT-000033](features/records/FEAT-000033.json), [FEAT-000034](features/records/FEAT-000034.json), [FEAT-000035](features/records/FEAT-000035.json) |
| [FEAT-000037](features/records/FEAT-000037.json) | [FEAT-000013](features/records/FEAT-000013.json) |
| [FEAT-000038](features/records/FEAT-000038.json) | [FEAT-000009](features/records/FEAT-000009.json), [FEAT-000014](features/records/FEAT-000014.json) |
| [FEAT-000039](features/records/FEAT-000039.json) | [FEAT-000007](features/records/FEAT-000007.json), [FEAT-000015](features/records/FEAT-000015.json), [FEAT-000062](features/records/FEAT-000062.json) |
| [FEAT-000040](features/records/FEAT-000040.json) | [FEAT-000032](features/records/FEAT-000032.json), [FEAT-000037](features/records/FEAT-000037.json) |
| [FEAT-000041](features/records/FEAT-000041.json) | [FEAT-000007](features/records/FEAT-000007.json), [FEAT-000009](features/records/FEAT-000009.json), [FEAT-000062](features/records/FEAT-000062.json) |
| [FEAT-000042](features/records/FEAT-000042.json) | [FEAT-000005](features/records/FEAT-000005.json), [FEAT-000009](features/records/FEAT-000009.json) |
| [FEAT-000043](features/records/FEAT-000043.json) | [FEAT-000016](features/records/FEAT-000016.json), [FEAT-000017](features/records/FEAT-000017.json), [FEAT-000018](features/records/FEAT-000018.json) |
| [FEAT-000044](features/records/FEAT-000044.json) | [FEAT-000016](features/records/FEAT-000016.json), [FEAT-000017](features/records/FEAT-000017.json) |
| [FEAT-000045](features/records/FEAT-000045.json) | [FEAT-000006](features/records/FEAT-000006.json), [FEAT-000009](features/records/FEAT-000009.json), [FEAT-000014](features/records/FEAT-000014.json) |
| [FEAT-000046](features/records/FEAT-000046.json) | [FEAT-000009](features/records/FEAT-000009.json), [FEAT-000014](features/records/FEAT-000014.json), [FEAT-000043](features/records/FEAT-000043.json) |
| [FEAT-000047](features/records/FEAT-000047.json) | [FEAT-000022](features/records/FEAT-000022.json), [FEAT-000043](features/records/FEAT-000043.json), [FEAT-000044](features/records/FEAT-000044.json) |
| [FEAT-000048](features/records/FEAT-000048.json) | [FEAT-000031](features/records/FEAT-000031.json), [FEAT-000042](features/records/FEAT-000042.json), [FEAT-000047](features/records/FEAT-000047.json) |
| [FEAT-000049](features/records/FEAT-000049.json) | [FEAT-000023](features/records/FEAT-000023.json), [FEAT-000047](features/records/FEAT-000047.json), [FEAT-000048](features/records/FEAT-000048.json) |
| [FEAT-000050](features/records/FEAT-000050.json) | [FEAT-000001](features/records/FEAT-000001.json), [FEAT-000002](features/records/FEAT-000002.json), [FEAT-000006](features/records/FEAT-000006.json), [FEAT-000015](features/records/FEAT-000015.json), [FEAT-000062](features/records/FEAT-000062.json) |
| [FEAT-000051](features/records/FEAT-000051.json) | [FEAT-000037](features/records/FEAT-000037.json), [FEAT-000042](features/records/FEAT-000042.json) |
| [FEAT-000052](features/records/FEAT-000052.json) | [FEAT-000019](features/records/FEAT-000019.json), [FEAT-000032](features/records/FEAT-000032.json), [FEAT-000037](features/records/FEAT-000037.json) |
| [FEAT-000053](features/records/FEAT-000053.json) | [FEAT-000009](features/records/FEAT-000009.json), [FEAT-000042](features/records/FEAT-000042.json), [FEAT-000062](features/records/FEAT-000062.json) |
| [FEAT-000054](features/records/FEAT-000054.json) | [FEAT-000019](features/records/FEAT-000019.json), [FEAT-000032](features/records/FEAT-000032.json), [FEAT-000051](features/records/FEAT-000051.json) |
| [FEAT-000055](features/records/FEAT-000055.json) | [FEAT-000020](features/records/FEAT-000020.json), [FEAT-000033](features/records/FEAT-000033.json), [FEAT-000052](features/records/FEAT-000052.json), [FEAT-000054](features/records/FEAT-000054.json) |
| [FEAT-000056](features/records/FEAT-000056.json) | [FEAT-000044](features/records/FEAT-000044.json), [FEAT-000046](features/records/FEAT-000046.json), [FEAT-000047](features/records/FEAT-000047.json) |
| [FEAT-000057](features/records/FEAT-000057.json) | [FEAT-000010](features/records/FEAT-000010.json), [FEAT-000014](features/records/FEAT-000014.json), [FEAT-000038](features/records/FEAT-000038.json) |
| [FEAT-000058](features/records/FEAT-000058.json) | [FEAT-000032](features/records/FEAT-000032.json), [FEAT-000037](features/records/FEAT-000037.json), [FEAT-000052](features/records/FEAT-000052.json) |
| [FEAT-000059](features/records/FEAT-000059.json) | [FEAT-000024](features/records/FEAT-000024.json), [FEAT-000025](features/records/FEAT-000025.json), [FEAT-000050](features/records/FEAT-000050.json) |
| [FEAT-000060](features/records/FEAT-000060.json) | [FEAT-000019](features/records/FEAT-000019.json), [FEAT-000037](features/records/FEAT-000037.json), [FEAT-000051](features/records/FEAT-000051.json), [FEAT-000052](features/records/FEAT-000052.json) |
| [FEAT-000061](features/records/FEAT-000061.json) | [FEAT-000032](features/records/FEAT-000032.json), [FEAT-000047](features/records/FEAT-000047.json), [FEAT-000052](features/records/FEAT-000052.json), [FEAT-000060](features/records/FEAT-000060.json) |
| [FEAT-000062](features/records/FEAT-000062.json) | [FEAT-000009](features/records/FEAT-000009.json) |
| [FEAT-000063](features/records/FEAT-000063.json) | [FEAT-000026](features/records/FEAT-000026.json), [FEAT-000027](features/records/FEAT-000027.json), [FEAT-000029](features/records/FEAT-000029.json) |
| [FEAT-000064](features/records/FEAT-000064.json) | [FEAT-000010](features/records/FEAT-000010.json), [FEAT-000011](features/records/FEAT-000011.json), [FEAT-000033](features/records/FEAT-000033.json), [FEAT-000048](features/records/FEAT-000048.json), [FEAT-000051](features/records/FEAT-000051.json), [FEAT-000057](features/records/FEAT-000057.json) |
