# MCP Mapping — DemoForge Mock Tool Gateway

This file describes how the current HTTP mock tool gateway functions map
to future production MCP servers. It is **not** required for the demo to
run; it exists to make the swap-in path explicit.

## Tool → MCP mapping

| Current mock tool function | Future MCP tool | Notes |
| --- | --- | --- |
| `mock_brief.get_scenario` | `scenario.brief_lookup` | Replace HTTP gateway with real client brief / CRM source |
| `mock_brief.list_preferences` | `scenario.preferences_lookup` | Read client style preferences from CMS / design system |
| `mock_reference.list_styles` | `design.reference_lookup` | Pull from real design system registry (e.g. ZeroHeight) |
| `mock_reference.list_components` | `design.component_catalog` | Pull from shadcn / Material / corporate design system |
| `mock_database.list_models` | `schema.data_models` | Read from OpenAPI / GraphQL schema of the project |
| `mock_probe.check_endpoint` | `synthetic_probe.check` | Replace with Playwright / k6 probe |
| `mock_screenshot.capture` | `screenshot.capture` | Replace with Playwright screenshot of the running URL |
| `mock_repo.commit` | `git.commit` | Replace with real GitHub / Gitee commit |
| `mock_ci.run` | `ci.run_pipeline` | Replace with GitHub Actions / Cloud Build pipeline |
| `mock_hosting.deploy` | `vercel.deploy_preview` | Use Vercel CLI / API with real `VERCEL_TOKEN` |
| `mock_hosting.list_deployments` | `vercel.list_deployments` | List real Vercel preview deployments |

## Swap-in path

1. Stand up a real MCP server implementing one or more of the above tools.
2. Edit `agents/<id>/Agent.md` tool contracts from
   `POST <MOCK_TOOL_BASE_URL>/tools/{scenario_id}/<fn>` to
   `mcp://<server>/<fn>`.
3. Update `at/team_spec.json` `tool_gateway.call_pattern` accordingly.
4. Re-run the same `at/run_demo_task_message.md` incidents / briefs.
5. Drop the mock gateway once all Workers point to real MCP tools.

## Why HTTP gateway first

- Worker agents can run inside AgentTeams Docker containers that may not
  have access to the project source tree. An HTTP gateway is reachable
  across the Docker bridge network.
- The mock server is pure stdlib, so no extra install step is required
  in the runbook.
- Swapping the gateway URL is a one-line edit per Worker spec.
