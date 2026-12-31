"""Node IDs carry the comfydv prefix, and saved workflows migrate on load.

ComfyUI keeps one class for each node ID, and the pack that loads last wins.
ComfyLab-Pack also registers ``FormatString``, so one of the two nodes
disappeared (ADR-018). Each comfydv node ID now starts with ``DV_``.
``src/js/node_id_migration.js`` renames the released IDs in a saved workflow
before ComfyUI builds the graph.
"""

import json
import re
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
JS_DIR = ROOT / "src" / "js"
MIGRATION_JS = JS_DIR / "node_id_migration.js"

# The IDs that 0.2.0 released. Saved workflows can contain any of them.
RELEASED_IDS = frozenset(
    {
        "ChatCompletion",
        "CircuitBreaker",
        "FormatString",
        "LLMLoadModel",
        "LLMModelSelector",
        "LLMUnloadModel",
        "LlamaCppClient",
        "OllamaClient",
        "OllamaDebugHistory",
        "OllamaHeaderBasicAuth",
        "OllamaHeaderBearerToken",
        "OllamaHeaderCustom",
        "OllamaHistoryLength",
        "OllamaOptionDisableThinking",
        "OllamaOptionExtraBody",
        "OllamaOptionMaxTokens",
        "OllamaOptionRefusalRetry",
        "OllamaOptionRepeatPenalty",
        "OllamaOptionSeed",
        "OllamaOptionTemperature",
        "OllamaOptionTopK",
        "OllamaOptionTopP",
        "RandomChoice",
    }
)


# ---------------------------------------------------------------------------
# Python registration
# ---------------------------------------------------------------------------


def test_every_node_id_has_the_prefix():
    from comfydv import NODE_CLASS_MAPPINGS, NODE_ID_PREFIX

    assert NODE_ID_PREFIX == "DV_"
    assert all(node_id.startswith("DV_") for node_id in NODE_CLASS_MAPPINGS)


def test_each_released_id_has_exactly_one_prefixed_replacement():
    from comfydv import LEGACY_NODE_IDS, NODE_CLASS_MAPPINGS

    assert set(LEGACY_NODE_IDS.values()) == RELEASED_IDS
    assert set(LEGACY_NODE_IDS) == set(NODE_CLASS_MAPPINGS)
    for new_id, old_id in LEGACY_NODE_IDS.items():
        assert new_id == f"DV_{old_id}"


def test_display_names_do_not_change():
    from comfydv import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

    assert set(NODE_DISPLAY_NAME_MAPPINGS) == set(NODE_CLASS_MAPPINGS)
    assert (
        NODE_DISPLAY_NAME_MAPPINGS["DV_FormatString"]
        == "Format String (Python f-strings)"
    )
    assert NODE_DISPLAY_NAME_MAPPINGS["DV_RandomChoice"] == "Random Choice"
    assert NODE_DISPLAY_NAME_MAPPINGS["DV_ChatCompletion"] == "Chat Completion"


def test_the_package_init_is_the_only_registration():
    """A second NODE_CLASS_MAPPINGS in a node module can drift from the real one."""
    for path in (ROOT / "src" / "comfydv").rglob("*.py"):
        if path.name == "__init__.py" and path.parent.name == "comfydv":
            continue
        assert not re.search(
            r"^NODE_CLASS_MAPPINGS\s*=", path.read_text(), re.MULTILINE
        ), path


# ---------------------------------------------------------------------------
# Frontend extensions and example workflows use the new IDs
# ---------------------------------------------------------------------------


def _js_string_literals(path: Path) -> set[str]:
    """Each whole word in the code: quoted strings and object keys.

    Comments are removed first, because they can name the Python classes,
    which keep their names. `DV_FormatString` does not match `FormatString`,
    because `_` and `F` are both word characters, so there is no word
    boundary between them.
    """
    code = re.sub(r"/\*.*?\*/|//[^\n]*", "", path.read_text(), flags=re.DOTALL)
    return set(re.findall(r"\b([A-Za-z]+)\b", code))


@pytest.mark.parametrize(
    "path",
    sorted(p for p in JS_DIR.glob("*.js") if p.name != "node_id_migration.js"),
    ids=lambda p: p.name,
)
def test_frontend_extensions_name_only_prefixed_ids(path):
    stale = sorted(_js_string_literals(path) & RELEASED_IDS)
    assert not stale, f"{path.name} still names released IDs: {stale}"


def test_example_workflows_use_prefixed_ids():
    for path in (ROOT / "workflows").glob("*.json"):
        data = json.loads(path.read_text())
        types = {
            node.get("class_type") or node.get("type")
            for node in (data.values() if "nodes" not in data else data["nodes"])
            if isinstance(node, dict)
        }
        assert not types & RELEASED_IDS, (path.name, sorted(types & RELEASED_IDS))


# ---------------------------------------------------------------------------
# The workflow migration (src/js/node_id_migration.js)
# ---------------------------------------------------------------------------

NODE = shutil.which("node")


def _migrate(graph: dict, registered: list[str]) -> tuple[dict, list]:
    """Run migrateLegacyNodeIds() in Node.js on a copy of `graph`."""
    if NODE is None:
        pytest.skip("Node.js is not installed")  # ty: ignore[too-many-positional-arguments]
    script = textwrap.dedent(
        """
        import { migrateLegacyNodeIds } from %s;
        const input = JSON.parse(process.argv[1]);
        const registered = new Set(JSON.parse(process.argv[2]));
        const ourIds = new Set(JSON.parse(process.argv[3]));
        const renamed = migrateLegacyNodeIds(input, {
          ourIds,
          isRegistered: (type) => registered.has(type),
        });
        console.log(JSON.stringify({ graph: input, renamed }));
        """
    ) % json.dumps(MIGRATION_JS.as_uri())
    our_ids = sorted(f"DV_{node_id}" for node_id in RELEASED_IDS)
    result = subprocess.run(
        [
            NODE,
            "--input-type=module",
            "-e",
            script,
            json.dumps(graph),
            json.dumps(registered),
            json.dumps(our_ids),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(result.stdout)
    return out["graph"], out["renamed"]


def _ours_format_string(node_id=1, **properties):
    return {
        "id": node_id,
        "type": "FormatString",
        "widgets_values": ["Simple", "Hello {name}", ""],
        "properties": {"Node name for S&R": "FormatString", **properties},
    }


def _lab_format_string(node_id=2, **properties):
    return {
        "id": node_id,
        "type": "FormatString",
        "widgets_values": ["first arg by name: {arg0}, second by index: {1}"],
        "properties": {"Node name for S&R": "FormatString", **properties},
    }


def test_our_format_string_migrates_when_another_pack_owns_the_old_id():
    graph, renamed = _migrate(
        {"nodes": [_ours_format_string()]}, registered=["FormatString"]
    )
    node = graph["nodes"][0]
    assert node["type"] == "DV_FormatString"
    assert node["properties"]["Node name for S&R"] == "DV_FormatString"
    assert renamed == [{"id": 1, "from": "FormatString", "to": "DV_FormatString"}]


def test_the_comfylab_format_string_is_left_alone():
    graph, renamed = _migrate(
        {
            "nodes": [
                _lab_format_string(),
                _lab_format_string(node_id=3, cnr_id="comfylab-pack"),
            ]
        },
        registered=["FormatString"],
    )
    assert [n["type"] for n in graph["nodes"]] == ["FormatString", "FormatString"]
    assert renamed == []


def test_a_node_saved_with_our_registry_id_migrates():
    graph, _ = _migrate(
        {
            "nodes": [
                {"id": 4, "type": "RandomChoice", "properties": {"cnr_id": "comfydv"}},
                {
                    "id": 5,
                    "type": "CircuitBreaker",
                    "properties": {"aux_id": "darth-veitcher/comfydv"},
                },
            ]
        },
        registered=["RandomChoice", "CircuitBreaker"],
    )
    assert [n["type"] for n in graph["nodes"]] == [
        "DV_RandomChoice",
        "DV_CircuitBreaker",
    ]


def test_a_node_saved_by_another_pack_keeps_its_id():
    graph, renamed = _migrate(
        {
            "nodes": [
                {"id": 6, "type": "RandomChoice", "properties": {"cnr_id": "other"}}
            ]
        },
        registered=[],
    )
    assert graph["nodes"][0]["type"] == "RandomChoice"
    assert renamed == []


def test_an_unclaimed_old_id_without_provenance_migrates():
    graph, _ = _migrate(
        {"nodes": [{"id": 7, "type": "ChatCompletion", "properties": {}}]},
        registered=[],
    )
    assert graph["nodes"][0]["type"] == "DV_ChatCompletion"


def test_an_old_id_that_another_pack_owns_is_not_taken_without_evidence():
    graph, _ = _migrate(
        {"nodes": [{"id": 8, "type": "LlamaCppClient", "properties": {}}]},
        registered=["LlamaCppClient"],
    )
    assert graph["nodes"][0]["type"] == "LlamaCppClient"


def test_nodes_inside_subgraphs_migrate():
    graph, renamed = _migrate(
        {
            "nodes": [],
            "definitions": {"subgraphs": [{"nodes": [_ours_format_string(9)]}]},
        },
        registered=["FormatString"],
    )
    assert graph["definitions"]["subgraphs"][0]["nodes"][0]["type"] == (
        "DV_FormatString"
    )
    assert len(renamed) == 1


def test_prefixed_and_unknown_nodes_are_untouched():
    nodes = [
        {"id": 10, "type": "DV_FormatString", "properties": {}},
        {"id": 11, "type": "KSampler", "properties": {}},
    ]
    graph, renamed = _migrate({"nodes": nodes}, registered=["KSampler"])
    assert [n["type"] for n in graph["nodes"]] == ["DV_FormatString", "KSampler"]
    assert renamed == []
