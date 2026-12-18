# LFVM retirement decisions

## Version-Issues-Hub (VIB): retired from LFVM use

- **Owner decision:** December 18, 2026. Do not discover, load, run, or recommend this branch for current LFVM work. Treat it as historical only. No active LFVM workflow or handoff may require VIB.
- **Scope:** Only LFVM’s `Version-Issues-Hub` branch, observed at [`3a81d55`](https://github.com/vixttha/LFVM/commit/3a81d55c23850b089084d48a925b1765147379dd). The branch is retained. The standalone VIB repository is unaffected.
- **Reason:** The owner no longer wants to rely on VIB in LFVM and wants to prevent agents from mistaking the old installation for an active tool. No LFVM-specific VIB runtime failure was verified. The separate Provenistem catalog failure was repaired without VIB.
- **Evidence:** [LFVM issue #1](https://github.com/vixttha/LFVM/issues/1). A.R.C.H. already records the branch as Not Participating. This note records the owner’s decision; it is not a formal lifecycle event or a provider ref change. Required provider dependency evidence was not fully available, so the canonical disposition has not been rewritten.
