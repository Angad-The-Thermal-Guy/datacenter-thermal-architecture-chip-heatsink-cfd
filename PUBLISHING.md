# Publishing checklist

## 1. Replace the placeholder

Search the repository for `YOUR-GITHUB-USERNAME` and replace it with your GitHub username. It appears in:

- `README.md` (interactive viewer link)
- `site/index.html` (back-to-repository link)
- `docs/linkedin_post.md`

## 2. Create the repository (GitHub Desktop)

1. GitHub Desktop: **File > Add local repository**, choose this folder, accept "create a repository here".
2. Name: `datacenter-thermal-architecture-chip-heatsink-cfd`. Leave "Initialize with README" unticked (one exists).
3. Commit everything ("Initial public release"), then **Publish repository**. Untick "Keep this code private".

## 3. Turn on the 3D viewer (GitHub Pages)

Repository **Settings > Pages > Build and deployment**: Source = "Deploy from a branch", Branch = `main`,
folder = `/ (root)`. After a minute the viewer is live at
`https://YOUR-GITHUB-USERNAME.github.io/datacenter-thermal-architecture-chip-heatsink-cfd/site/`
(the README already links there).

## 4. Make it visible

- **About box** (gear icon on the repo page): description "CFD design of a liquid cold plate and blade plumbing
  for a 13.44 MW GPU datacenter: Ansys Fluent, Python hand calcs, parametric CAD", website = the Pages URL,
  topics: `cfd`, `ansys-fluent`, `thermal-management`, `heat-transfer`, `data-center`, `liquid-cooling`, `cadquery`, `python`.
- **Pin** it on your profile (Customize your pins).
- Social preview (Settings > General > Social preview): upload `figures/renders/hero_cold_plate.png`.

## 5. Before you share it

- Run `pytest -q` and `python -m analysis.run_all` once on your machine.
- `cfd/pyfluent/setup_and_run.py` has never been executed. Say so if asked, or run it once on the 0.85 M mesh.
- Re-read `docs/interview_QA.md`. Every number in the README is one you should be able to derive.
