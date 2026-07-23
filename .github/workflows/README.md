# GitHub Actions workflows

Empty in this pass — explicitly instructed not to add workflow content
here yet.

**One technical point worth flagging rather than leaving implicit:**
GitHub Actions only auto-discovers workflow files placed directly in
`.github/workflows/`. The CI pipeline skeleton built at Milestone M0
currently lives at `infra/docker-compose.yml`'s sibling,
`infra/ci/pipeline.yml` — a real, complete pipeline definition, but in a
location GitHub itself won't execute automatically. When workflow content
is authorized for this folder, the likely options are: move
`infra/ci/pipeline.yml` here directly, or keep it in `infra/ci/` as the
canonical source and add a thin file here that includes/references it
(GitHub Actions doesn't natively support cross-directory includes the way
some CI systems do, so in practice this usually means duplicating or
relocating, not referencing). Noting the tradeoff now so it isn't
rediscovered as a surprise later.
