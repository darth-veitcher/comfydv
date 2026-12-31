import { app } from "../../scripts/app.js";
import { NODE_ID_PREFIX, migrateLegacyNodeIds } from "./node_id_migration.js";

/**
 * Rename comfydv's released node IDs ("FormatString") to the prefixed IDs
 * ("DV_FormatString") when a saved workflow loads (ADR-018). The rules are in
 * node_id_migration.js.
 *
 * ComfyUI serves this file at /extensions/<pack folder>/migrate_node_ids.js,
 * and it reports each node's pack as python_module "custom_nodes.<pack
 * folder>". The folder name lets this extension collect only this pack's
 * prefixed IDs, whatever the folder is called.
 */
const PACK_FOLDER = decodeURIComponent(
    new URL(import.meta.url).pathname.split("/").at(-2) ?? "",
);
const ourIds = new Set();

function isThisPack(nodeData) {
    const module = String(nodeData?.python_module ?? "").split("@")[0];
    return module === `custom_nodes.${PACK_FOLDER}`;
}

app.registerExtension({
    name: "comfydv.migrateNodeIds",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData?.name?.startsWith(NODE_ID_PREFIX) && isThisPack(nodeData)) {
            ourIds.add(nodeData.name);
        }
    },

    async beforeConfigureGraph(graphData) {
        const renamed = migrateLegacyNodeIds(graphData, {
            ourIds,
            isRegistered: (type) => type in (globalThis.LiteGraph?.registered_node_types ?? {}),
        });
        if (renamed.length) {
            console.info(
                `comfydv: renamed ${renamed.length} node(s) to the ${NODE_ID_PREFIX} IDs:`,
                renamed,
            );
        }
    },
});
