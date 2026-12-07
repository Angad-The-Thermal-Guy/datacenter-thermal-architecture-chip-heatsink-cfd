# 09. How AI was used

I want to be precise about this, because a reviewer should know which parts of this repository are
engineering work from the project and which parts are presentation built afterwards.

## During the project (MIE1242, fall 2025)

All CFD modelling, meshing, simulations, parametric sweeps, the blade-optimisation method and the design
decisions in [`decision_log.md`](decision_log.md) were done by our team in Ansys Fluent and MATLAB. As the
report's own acknowledgement states, ChatGPT and Grok were used only to proofread report text.

## Building this repository (December 2026)

I used Claude (Anthropic) as an assistant to turn the report into this repository:

| Task | What the AI did | What I did |
|---|---|---|
| Data | extracted the sweep tables and figure values from the report into `data/` | checked rows against the report |
| CAD | wrote the CadQuery rebuild from my dimensions, the volume checks and the renders | set the parameters, checked the geometry against the report figures |
| Hand calcs | wrote the correlation code and the tests | chose what to compare and judged where agreement was good enough |
| Optimizer port | translated the appendix MATLAB to Python and reproduced the report's numbers | confirmed the result matches what we ran |
| Post-project re-analysis | ran the sensitivity study, the surrogate comparison and the data checks | reviewed every finding and decided what goes in the docs |
| Writing | drafted the README and docs in my voice from the report | edited, corrected and approved every claim |

Nothing in the results was invented: every number traces either to a CFD run in the report
([`data/`](../data)) or to a script in [`analysis/`](../analysis) that anyone can run
(`python -m analysis.run_all`, `pytest`).
