# ADR-018: Prefix each node ID with `DV_`, and migrate saved workflows when they load

## Status

> Accepted

_Date:_ 2026-12-31
_Deciders:_ darth-veitcher

---

## Context

ComfyUI keeps one class for each node ID. Each pack writes its nodes into one shared
`NODE_CLASS_MAPPINGS`. ComfyUI reads `custom_nodes/` with `os.listdir()` and does not sort it, so the
pack that loads last wins. ComfyUI does not let a pack replace a core node ID, but it lets a pack
replace the node ID of another pack.

comfydv 0.2.0 and earlier registered bare IDs such as `FormatString` and `RandomChoice`.
ComfyLab-Pack (`bugltd/ComfyLab-Pack`) also registers `FormatString`, because it uses the Python
class name as the ID. With both packs installed, "Format String (Python f-strings)" disappeared from
the node search. Saved workflows then built the other pack's node, which has different widgets.

The ComfyUI Manager node map shows more possible clashes: `FormatString` with
`mullakhmetov/comfyui_dynamic_util_nodes`, `LlamaCppClient` with
`fidecastro/comfyui-llamacpp-client`, and ten `Ollama*` IDs with the maintainer's older pack
`comfyui-ollama-model-manager`. The map did not show the ComfyLab-Pack clash, so other clashes can
exist.

## Decision

1. Each comfydv node ID starts with `DV_`, for example `DV_FormatString`. The display names do not
   change. `src/comfydv/__init__.py` keeps one table of the released IDs, and it builds
   `NODE_CLASS_MAPPINGS`, `NODE_DISPLAY_NAME_MAPPINGS` and `LEGACY_NODE_IDS` from that table.
2. The frontend extension `src/js/migrate_node_ids.js` renames the released IDs in a saved workflow,
   from ComfyUI's `beforeConfigureGraph` hook. ComfyUI calls this hook before it looks for missing
   node types, so the workflow loads without a "missing nodes" message.
3. The migration renames a saved node only when the node is comfydv's
   (`src/js/node_id_migration.js`):
   - A node with `properties.cnr_id` `comfydv`, or an `aux_id` that ends in `/comfydv`, is ours.
   - A node with a different `cnr_id` or `aux_id` belongs to another pack. It keeps its ID.
   - A node with no pack ID is ours when its fingerprint matches. A fingerprint is a check of the
     saved widget values of one node type. For `FormatString`, the first widget value is `Simple` or
     `Jinja2`.
   - Without a fingerprint, a node with no pack ID is ours only when no other pack registers the
     released ID now.
4. comfydv does not register the released IDs as aliases. An alias would clash with the other packs
   again.

## Consequences

**Easier:**
- comfydv and ComfyLab-Pack, or any pack with a bare ID, work in the same ComfyUI.
- Saved workflows in the canvas format keep working. Each comfydv node gets its new ID when the
  workflow loads, and the workflow keeps it when you save it again.

**Harder / constrained:**
- An API-format workflow, or a script that posts to `/prompt`, must use the new `class_type`. The
  migration runs only in the frontend.
- A saved node with no pack ID, no fingerprint, and a released ID that another pack registers keeps
  the class of the other pack. Replace it by hand.
- A new node must use the `DV_` prefix. `tests/test_node_ids.py` fails for an ID without it.

## Considered Alternatives

### Alternative A: Keep the bare IDs

**Why rejected:** The node that wins depends on the folder order of each computer. A user can lose
the node, or load the other pack's node into a saved workflow, with no error.

### Alternative B: Register the released IDs as hidden aliases

**Why rejected:** An alias is the same clash. When comfydv loads last, it replaces the other pack's
node.

### Alternative C: Rename only `FormatString`

**Why rejected:** The other short IDs have the same risk, and some clash already. One rename now
costs less than one rename for each clash.

---

## Links

- Related ADRs: [ADR-007](ADR-007-llm-provider-adapter-pattern.md) (the 0.2.0 node renames)
