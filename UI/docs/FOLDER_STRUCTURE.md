# Folder Structure

The repository follows a production AI app layout inspired by the reference architecture:

```text
UI/
  backend/app/        FastAPI entrypoint, config, API schemas, routes, Dockerfile
  components/         Reusable retrieval and reranking components
  services/           Core orchestration, cache, conversation, rewriting, routing
  prompts/            Versioned prompt templates and registry
  agents/             Specialist intelligence agents and tool adapters
  security/           Input, content, and output guardrails
  evaluation/         Golden dataset, offline eval, online monitoring, eval outputs
  observability/      Trace spans, reviewer feedback, cost tracking
  data/               Local raw, processed, and index configuration folders
  scripts/            Seed, migrate, and healthcheck scripts
  frontend/           Next.js UI, separately containerized
  tests/              Retrieval, cache, routing, and API-ready tests
  docs/               Architecture, API reference, deployment, and operations docs
  .codex/rules/       AI coding agent context and project rules
```
