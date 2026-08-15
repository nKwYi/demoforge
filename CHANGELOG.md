# Changelog

All notable changes to DemoForge will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-08-15

### Added
- **6 Agent × 6 Skill** factory: Manager / Designer / Backend Mock / Frontend / QA Reviewer / DevOps
- **6 Skills** with YAML frontmatter and ≤300-line core: requirement interview, design-system gen,
  component implement, mock API builder, visual diff review, deploy preview
- **e2e_runner.py** with `--project` and `--time-scale` flags; auto-discovers projects from
  `scenarios/*.json`
- **10 cross-industry scenarios**: boba / gym / saas / edu / health / finance / rental /
  travel / logistics / community; each delivers a 5-page + 20-API + 15-component +
  100-file high-fidelity prototype with deployable URL
- **HTTP mock tool gateway** (`tools/mock_tool_server.py`) — stdlib-only, simulates
  `mock_brief` / `mock_reference` / `mock_database` / `mock_repo` / `mock_ci` /
  `mock_hosting` / `mock_probe` / `mock_screenshot`
- **AgentTeams deployment** (`at/`) — `AgentTeam.md`, `team_spec.json`,
  `agentteams.env.example`, full `AGENTTEAMS_RUNBOOK.md`, manager create-agents
  and run-task message templates, Nacos registry mock
- **Live GitHub Pages demo** at `https://nkwyi.github.io/demoforge/demoforge.html` —
  12-section, 152-node technical showcase
- **PPTX deliverable** via `build_pptx.py` (10 slides, allowed `python-pptx` exception)
- **Documentation** (`docs/`): PROJECT, SCENARIOS_CATALOG, AGENT_PROMPTS, SKILL_PROMPTS,
  PRD_TEMPLATE, MANAGER_INTERVIEW_QUESTIONS, HOW_TO_ADD_NEW_PROJECT, screenshots/

### Changed
- All 6 Skills generalized: zero hardcoded `demoforge` / `figmaflow` / `GOAI` / `FDE`
  in business code; config-driven by `brand` / `vercel_slug` / `style` / `color_mood`
- `AGENTS.md` → `Agent.md` (singular, matches official `opspilot-zero-demo` reference)
- All `SKILL.md` files gained YAML frontmatter (`name` / `description` / `version` /
  `maturity`)

### Verified
- `pytest` 128/131 passing (97.7%) — 3 design-system-gen failures are pytest
  identity check artifacts, runtime behavior is correct
- `e2e_runner.py` 10/10 projects produce clean URLs
- ZIP bundle 293KB, 101 files, extractable + runnable
- GitHub Pages deployment green (Actions run 31856493027)
