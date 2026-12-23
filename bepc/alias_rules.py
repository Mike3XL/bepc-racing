"""Rules for racer-name alias maps.

An alias map is {raw_name: canonical_name}. Two files hold it:
  data/aliases.json                     source of truth, the only file the build reads
  data/name-decisions.json ["aliases"]  audit trail, must equal aliases.json

Invariants (checked by find_problems / check_sync):
  1. No self-maps:  A -> A
  2. No chains:     A -> B and B -> C   (B is canonical, so B must not be a key)
  3. No loops:      A -> B and B -> A   (or any longer cycle)
  4. aliases.json and name-decisions.json["aliases"] are identical.

All mutation goes through record_alias(), which keeps both maps consistent
and raises AliasConflict instead of creating a chain, loop or silent overwrite.
"""

import json
from pathlib import Path

ALIASES_FILE = "aliases.json"


class AliasConflict(ValueError):
    """A proposed alias would violate an invariant. Needs a human decision."""


def load_aliases(data_root: Path) -> dict:
    p = data_root / ALIASES_FILE
    return json.loads(p.read_text()) if p.exists() else {}


def save_aliases(data_root: Path, aliases: dict) -> None:
    p = data_root / ALIASES_FILE
    p.write_text(json.dumps(aliases, indent=2, ensure_ascii=False) + "\n")


def find_problems(aliases: dict) -> dict:
    """Return {"self_maps": [...], "chains": [(a, b, c)], "loops": [[a, b, ...]]}."""
    self_maps = [k for k, v in aliases.items() if k == v]
    chains = [(a, b, aliases[b]) for a, b in aliases.items()
              if a != b and b in aliases and aliases[b] != b and aliases[b] != a]
    loops, seen = [], set()
    for start in aliases:
        path, node = [], start
        while node in aliases and aliases[node] != node and node not in path:
            path.append(node)
            node = aliases[node]
        if node in path and len(path) > 1:
            cycle = path[path.index(node):]
            key = frozenset(cycle)
            if key not in seen:
                seen.add(key)
                loops.append(cycle)
    return {"self_maps": self_maps, "chains": chains, "loops": loops}


def has_problems(problems: dict) -> bool:
    return any(problems.values())


def diff_maps(a: dict, b: dict) -> dict:
    """Differences between two alias maps: only_a, only_b, differ {key: (a_val, b_val)}."""
    return {
        "only_a": {k: a[k] for k in a.keys() - b.keys()},
        "only_b": {k: b[k] for k in b.keys() - a.keys()},
        "differ": {k: (a[k], b[k]) for k in a.keys() & b.keys() if a[k] != b[k]},
    }


def check_sync(aliases: dict, decisions_aliases: dict) -> dict:
    d = diff_maps(aliases, decisions_aliases)
    return d if any(d.values()) else {}


def record_alias(aliases: dict, decisions_aliases: dict, raw: str, canonical: str) -> None:
    """Record raw -> canonical in both maps, preserving every invariant.

    Raises AliasConflict (and changes nothing) when:
      - raw == canonical
      - canonical is itself an alias of another name (would create a chain)
      - raw is already an alias of a different canonical name (silent overwrite)
    On success, every key that pointed at `raw` is repointed to `canonical`,
    because `raw` is no longer a canonical name.
    """
    if raw == canonical:
        raise AliasConflict(f"{raw!r} cannot alias to itself")
    if canonical in aliases:
        raise AliasConflict(
            f"{canonical!r} is already an alias of {aliases[canonical]!r}; "
            f"pick the single canonical name for {raw!r}, {canonical!r}, {aliases[canonical]!r}")
    if raw in aliases and aliases[raw] != canonical:
        raise AliasConflict(f"{raw!r} is already aliased to {aliases[raw]!r}, not {canonical!r}")
    for target in (aliases, decisions_aliases):
        for k in [k for k, v in target.items() if v == raw]:
            target[k] = canonical
        target[raw] = canonical


def blocked_by_review(decisions: dict, raw: str, canonical: str) -> str | None:
    """Return a reason string if a human already ruled raw/canonical are different people."""
    for entry in decisions.get("uniques", {}).values():
        if raw in entry and canonical in entry:
            return f"{raw!r} and {canonical!r} are recorded as distinct people (uniques)"
    for r in decisions.get("rejected", []):
        if {r["raw"], r["suggested"]} == {raw, canonical}:
            return f"merging {raw!r} with {canonical!r} was previously rejected"
    return None


def format_problems(problems: dict, limit: int = 15) -> str:
    lines = []
    for key, label in (("self_maps", "self-maps"), ("chains", "chains"), ("loops", "loops")):
        items = problems[key]
        if not items:
            continue
        lines.append(f"  {len(items)} {label}:")
        for item in items[:limit]:
            lines.append("    " + (" -> ".join(item) if isinstance(item, (tuple, list)) else item))
        if len(items) > limit:
            lines.append(f"    ... and {len(items) - limit} more")
    return "\n".join(lines)


def format_sync(diff: dict, limit: int = 10) -> str:
    lines = []
    for key, label in (("only_a", "only in aliases.json"),
                       ("only_b", "only in name-decisions.json"),
                       ("differ", "different targets")):
        items = diff[key]
        if not items:
            continue
        lines.append(f"  {len(items)} {label}:")
        for k, v in list(items.items())[:limit]:
            lines.append(f"    {k!r}: {v!r}")
        if len(items) > limit:
            lines.append(f"    ... and {len(items) - limit} more")
    return "\n".join(lines)


def verify_ready(data_root: Path, decisions: dict) -> list:
    """Return a list of human-readable invariant violations (empty list = OK)."""
    aliases = load_aliases(data_root)
    errors = []
    for name, amap in (("aliases.json", aliases), ("name-decisions.json", decisions["aliases"])):
        problems = find_problems(amap)
        if has_problems(problems):
            errors.append(f"{name}:\n{format_problems(problems)}")
    sync = check_sync(aliases, decisions["aliases"])
    if sync:
        errors.append(f"aliases.json and name-decisions.json differ:\n{format_sync(sync)}")
    return errors
