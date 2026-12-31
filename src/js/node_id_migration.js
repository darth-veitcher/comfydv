/**
 * Rename the released comfydv node IDs in a saved workflow (ADR-018).
 *
 * comfydv 0.2.0 and earlier registered bare IDs such as "FormatString".
 * ComfyUI keeps one class for each node ID, and the pack that loads last
 * wins, so another pack with the same ID (ComfyLab-Pack has "FormatString")
 * hid our node or lost its own. Each comfydv ID now starts with "DV_".
 *
 * This module has no ComfyUI imports, so the tests run it in Node.js.
 * migrate_node_ids.js calls it from ComfyUI's beforeConfigureGraph hook.
 */

export const NODE_ID_PREFIX = "DV_";

/** The comfydv Registry ID, and the end of its GitHub repository name. */
const OUR_CNR_ID = "comfydv";
const OUR_AUX_ID_SUFFIX = "/comfydv";

/**
 * Node-specific checks for a node that was saved without a pack ID, where
 * another pack registers the same released ID. Each check answers "is this
 * saved node ours?" from the saved widget values.
 */
const FINGERPRINTS = {
    // Our first widget is template_type. ComfyLab-Pack's only widget is a
    // free-text "format" string.
    FormatString: (node) =>
        Array.isArray(node.widgets_values) &&
        ["Simple", "Jinja2"].includes(node.widgets_values[0]),
};

/**
 * Says if a saved node belongs to comfydv, to another pack, or to neither.
 * @returns {"ours" | "theirs" | "unknown"}
 */
function provenance(node) {
    const props = node.properties ?? {};
    const cnr = typeof props.cnr_id === "string" ? props.cnr_id : undefined;
    const aux = typeof props.aux_id === "string" ? props.aux_id : undefined;
    if (cnr === OUR_CNR_ID || aux?.toLowerCase().endsWith(OUR_AUX_ID_SUFFIX)) {
        return "ours";
    }
    if (cnr !== undefined || aux !== undefined) return "theirs";
    return "unknown";
}

function isOurs(node, oldId, isRegistered) {
    const owner = provenance(node);
    if (owner !== "unknown") return owner === "ours";
    const fingerprint = FINGERPRINTS[oldId];
    if (fingerprint) return fingerprint(node);
    // No pack ID and no fingerprint: take the node only when no other pack
    // registers the old ID. Then the node is missing in any case.
    return !isRegistered(oldId);
}

function* allNodeLists(graph) {
    if (Array.isArray(graph?.nodes)) yield graph.nodes;
    for (const subgraph of graph?.definitions?.subgraphs ?? []) {
        if (Array.isArray(subgraph?.nodes)) yield subgraph.nodes;
    }
}

/**
 * Rename each saved comfydv node from its released ID to its prefixed ID.
 * Changes `graph` in place.
 *
 * @param {object} graph The workflow, as ComfyUI saves it.
 * @param {object} options
 * @param {Set<string>} options.ourIds The prefixed IDs that this comfydv registers.
 * @param {(type: string) => boolean} options.isRegistered True when a node
 *     class is registered for `type` now.
 * @returns {{id: unknown, from: string, to: string}[]} The renamed nodes.
 */
export function migrateLegacyNodeIds(graph, { ourIds, isRegistered }) {
    const renamed = [];
    for (const nodes of allNodeLists(graph)) {
        for (const node of nodes) {
            const oldId = node?.type;
            if (typeof oldId !== "string") continue;
            const newId = NODE_ID_PREFIX + oldId;
            if (!ourIds.has(newId) || !isOurs(node, oldId, isRegistered)) continue;
            node.type = newId;
            if (node.properties?.["Node name for S&R"] === oldId) {
                node.properties["Node name for S&R"] = newId;
            }
            renamed.push({ id: node.id, from: oldId, to: newId });
        }
    }
    return renamed;
}
