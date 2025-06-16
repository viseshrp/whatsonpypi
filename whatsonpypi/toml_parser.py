from __future__ import annotations

from pathlib import Path
from typing import Any

import click
from tomlkit import parse, dumps, table, item
from tomlkit.items import Array, Table


def _ensure_table(doc: Table, key: str) -> Table:
    """Ensure the presence of a table, creating if absent."""
    if key not in doc:
        doc[key] = table()
    return doc[key]


def _get_dependency_array(tbl: Table, group: str | None = None) -> Array:
    """
    Retrieve or create the dependency array from a pyproject table.
    """
    if group:
        optional_tbl = _ensure_table(tbl, "optional-dependencies")
        if group not in optional_tbl:
            optional_tbl[group] = item([])
        return optional_tbl[group]
    else:
        if "dependencies" not in tbl:
            tbl["dependencies"] = item([])
        return tbl["dependencies"]


def _update_dependency(deps: Array, pkg_name: str, new_entry: str) -> bool:
    """
    If the dependency exists, replace it with the new_entry.
    Returns True if replaced, False if added.
    """
    for i, dep in enumerate(deps):
        if dep.startswith(pkg_name + "==") or dep == pkg_name:
            deps[i] = new_entry
            return True
    deps.append(new_entry)
    return False


def add_package_to_pyproject(
    file_path: str | None,
    package: str,
    version: str | None,
    optional_group: str | None = None,
) -> None:
    """
    Add or replace a package entry to pyproject.toml in `[project]` or `[project.optional-dependencies]`.

    :param file_path: Path to `pyproject.toml`. If None, resolves to ./pyproject.toml.
    :param package: Package name (e.g., "httpx")
    :param version: Optional version (e.g., "0.27.0")
    :param optional_group: If set, adds under `[project.optional-dependencies.<group>]`
    """
    path = Path(file_path or "pyproject.toml")
    if not path.exists():
        raise FileNotFoundError(f"Could not find: {path}")

    text = path.read_text(encoding="utf-8")
    doc = parse(text)

    project = _ensure_table(doc, "project")
    deps = _get_dependency_array(project, optional_group)

    full_req = f"{package}=={version}" if version else package
    replaced = _update_dependency(deps, package, full_req)

    path.write_text(dumps(doc), encoding="utf-8")
    action = "🔁 Replaced" if replaced else "➕ Added"
    target = f"[project.optional-dependencies.{optional_group}]" if optional_group else "[project.dependencies]"
    click.secho(f"{action} {full_req} in {target}", fg="green")
