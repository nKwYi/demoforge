"""Build Next.js API Routes from data models + fake data.

Emits route *specs* (path/method/body/response/description) and optionally
writes Next.js Pages-Router handler files to disk.

Includes a merge strategy: when total route count exceeds MAX_ROUTES_THRESHOLD,
sub-resource endpoints (e.g. GET /users/:id/orders) are folded into the parent
detail route via a ?include= query param, per SKILL.md failure handling.
"""
from __future__ import annotations

import json
import os
from typing import Any

MAX_ROUTES_THRESHOLD = 30


# --- Helpers ---------------------------------------------------------------

def _pluralize(name: str) -> str:
    """Best-effort English pluralization for a PascalCase model name."""
    if not name:
        return name
    n = name.lower()
    if n.endswith("y") and len(n) > 1 and n[-2] not in "aeiou":
        return name[:-1] + "ies"
    if n.endswith("s") or n.endswith("x") or n.endswith("ch") or n.endswith("sh"):
        return name + "es"
    return name + "s"


def _model_names_lower(data_models: list[dict]) -> set[str]:
    return {m["name"].lower() for m in data_models}


def _hasmany_relations(data_models: list[dict]) -> list[tuple[str, str, str]]:
    """For each (parent, child) pair where child FK's parent, return (parent_plural_path, parent_name, child_name)."""
    out: list[tuple[str, str, str]] = []
    for parent in data_models:
        pname = parent["name"]
        pname_l = pname.lower()
        for child in data_models:
            if child["name"] == pname:
                continue
            for f in child.get("fields", []):
                if f.lower() == f"{pname_l}id":
                    parent_path = f"/api/{_pluralize(pname).lower()}"
                    out.append((parent_path, pname, child["name"]))
                    break
    return out


# --- Route spec builder ----------------------------------------------------

def build_routes(
    data_models: list[dict],
    fake_data: dict[str, list[dict]],
    complexity: str = "medium",
) -> list[dict[str, Any]]:
    """Build Next.js API route specs from data models.

    Each model yields 5 base routes: list / create / detail / update / delete.
    If total exceeds MAX_ROUTES_THRESHOLD, sub-resource GETs are merged into
    the parent detail route via a ?include= query param.
    """
    routes: list[dict[str, Any]] = []
    hasmany = _hasmany_relations(data_models)
    sub_resource_specs: list[tuple[str, dict[str, Any], str, str]] = []
    # tuple: (parent_path, parent_detail_route, child_name, child_plural)

    for model in data_models:
        name = model["name"]
        plural = _pluralize(name).lower()
        path = f"/api/{plural}"
        records = fake_data.get(plural) or fake_data.get(name.lower()) or []
        sample = records[0] if records else {}
        example_body = {k: v for k, v in sample.items() if k != "id"}

        # 1) List
        routes.append({
            "path": path,
            "method": "GET",
            "response": json.dumps(records, ensure_ascii=False),
            "description": f"List all {name} records (paginated)",
        })
        # 2) Create
        routes.append({
            "path": path,
            "method": "POST",
            "body": json.dumps(example_body, ensure_ascii=False),
            "response": json.dumps(sample, ensure_ascii=False),
            "description": f"Create a new {name}",
        })
        # 3) Detail
        detail = {
            "path": f"{path}/:id",
            "method": "GET",
            "response": json.dumps(sample, ensure_ascii=False),
            "description": f"Get a {name} by id (supports ?include= to embed related records)",
            "queryParams": [],
        }
        routes.append(detail)
        # 4) Update
        routes.append({
            "path": f"{path}/:id",
            "method": "PUT",
            "body": json.dumps(example_body, ensure_ascii=False),
            "response": json.dumps(sample, ensure_ascii=False),
            "description": f"Update a {name}",
        })
        # 5) Delete
        routes.append({
            "path": f"{path}/:id",
            "method": "DELETE",
            "response": json.dumps({"deleted": True, "id": 1}, ensure_ascii=False),
            "description": f"Delete a {name}",
        })

        # Record sub-resource candidates
        for parent_path, parent_name, child_name in hasmany:
            if parent_name == name:
                child_plural = _pluralize(child_name).lower()
                sub_resource_specs.append((parent_path, detail, child_name, child_plural))

    # Apply merge strategy
    total = len(routes) + len(sub_resource_specs)
    if total > MAX_ROUTES_THRESHOLD and sub_resource_specs:
        # Fold each sub-resource into the parent detail route's ?include= hint
        for parent_path, parent_detail, child_name, child_plural in sub_resource_specs:
            parent_detail.setdefault("queryParams", []).append({
                "name": "include",
                "value": child_plural,
                "description": f"Set ?include={child_plural} to embed {child_name} records inline",
            })
        # Annotate that merging happened
        for r in routes:
            if r.get("queryParams"):
                r["_merged"] = True
    else:
        # Emit the sub-resource endpoints
        for parent_path, _parent_detail, child_name, child_plural in sub_resource_specs:
            child_records = fake_data.get(child_plural) or fake_data.get(child_name.lower()) or []
            routes.append({
                "path": f"{parent_path}/:id/{child_plural}",
                "method": "GET",
                "response": json.dumps(child_records, ensure_ascii=False),
                "description": f"List {child_name} records belonging to a {parent_path.split('/')[-1]} (merged: ?include={child_plural})",
            })

    return routes


# --- Next.js Pages Router writer ------------------------------------------

def write_nextjs_pages(routes: list[dict[str, Any]], out_dir: str) -> list[str]:
    """Write Next.js Pages Router handler files to ``out_dir``. Returns file paths."""
    os.makedirs(out_dir, exist_ok=True)
    written: list[str] = []
    # Group routes by their destination file (path + whether list or detail)
    by_file: dict[str, list[dict[str, Any]]] = {}
    for route in routes:
        rel = _route_to_pages_relpath(route["path"], route["method"])
        if not rel:
            continue
        by_file.setdefault(rel, []).append(route)

    for rel, file_routes in by_file.items():
        full = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(_render_pages_handler(file_routes))
        written.append(full)
    return written


def _route_to_pages_relpath(path: str, method: str) -> str | None:
    """Map ``/api/users`` + method -> ``pages/api/users/index.ts`` (or ``[id].ts``)."""
    parts = [p for p in path.split("/") if p]
    if not parts:
        return None
    # Replace :id -> [id]
    parts = [f"[{p[1:]}]" if p.startswith(":") else p for p in parts]
    has_param = any(p.startswith("[") for p in parts)
    if has_param:
        # Detail / sub-resource: single file
        return "pages/api/" + "/".join(parts) + ".ts"
    # List/create live in index.ts
    return "pages/api/" + "/".join(parts) + "/index.ts"


def _render_pages_handler(routes: list[dict[str, Any]]) -> str:
    """Render a Pages Router handler supporting multiple methods."""
    header = [
        "// Auto-generated by skill-mock-api-builder (mock backend).",
        "import type { NextApiRequest, NextApiResponse } from \"next\";",
        "",
    ]
    consts: list[str] = []
    branches: list[str] = []
    for i, r in enumerate(routes):
        const_name = f"R_{r['method']}_{i}"
        body_const = f"B_{i}"
        if "body" in r and r["body"]:
            consts.append(f"const {body_const} = {r['body']};")
        consts.append(f"const {const_name} = {r['response']};")
        body_arg = f"req.body ?? {body_const}" if "body" in r else "undefined"
        branches.append(
            f"    if (req.method === \"{r['method']}\") {{\n"
            f"      const body = {body_arg};\n"
            f"      return res.status({200 if r['method'] in ('GET', 'PUT', 'DELETE') else 201})\n"
            f"        .json(typeof {const_name} === 'object' ? {const_name} : {const_name});\n"
            f"    }}"
        )
    body = "\n".join(consts + ["", "export default function handler(", "  req: NextApiRequest,", "  res: NextApiResponse", ") {"] + branches + [
        "  res.setHeader('Allow', ['" + "', '".join(r['method'] for r in routes) + "']);",
        "  res.status(405).json({ error: 'Method not allowed' });",
        "}",
    ])
    return "\n".join(header) + "\n" + body + "\n"


# --- App Router writer (Next.js 13+) --------------------------------------

def write_nextjs_app(routes: list[dict[str, Any]], out_dir: str) -> list[str]:
    """Write Next.js App Router ``route.ts`` handler files."""
    os.makedirs(out_dir, exist_ok=True)
    written: list[str] = []
    for route in routes:
        parts = [p for p in route["path"].split("/") if p]
        parts = [f"[{p[1:]}]" if p.startswith(":") else p for p in parts]
        rel = "app/api/" + "/".join(parts) + "/route.ts"
        full = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(_render_app_handler(route))
        written.append(full)
    return written


def _render_app_handler(route: dict[str, Any]) -> str:
    method = route["method"]
    body_const = ""
    if "body" in route and route["body"]:
        body_const = f"const EXAMPLE_BODY = {route['body']};\n\n"
    response_const = f"const RESPONSE = {route['response']};\n\n"
    if method == "GET":
        impl = "export async function GET(request: Request) {\n  return Response.json(RESPONSE);\n}\n"
    elif method == "POST":
        impl = (
            "export async function POST(request: Request) {\n"
            "  const body = await request.json().catch(() => ({}));\n"
            "  return Response.json({ ...EXAMPLE_BODY, ...body, id: 1 }, { status: 201 });\n"
            "}\n"
        )
    elif method == "PUT":
        impl = (
            "export async function PUT(request: Request, { params }: { params: Promise<{ id: string }> }) {\n"
            "  const { id } = await params;\n"
            "  const body = await request.json().catch(() => ({}));\n"
            "  return Response.json({ ...EXAMPLE_BODY, ...body, id: Number(id) });\n"
            "}\n"
        )
    elif method == "DELETE":
        impl = "export async function DELETE() {\n  return Response.json({ deleted: true, id: 1 });\n}\n"
    else:
        impl = "export async function GET() { return Response.json(RESPONSE); }\n"
    return (
        "// Auto-generated by skill-mock-api-builder (mock backend).\n"
        f"{response_const}{body_const}{impl}"
    )


__all__ = [
    "MAX_ROUTES_THRESHOLD",
    "build_routes",
    "write_nextjs_pages",
    "write_nextjs_app",
]
