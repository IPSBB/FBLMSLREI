/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/store/pos_store";

const STORAGE_KEY = "pos_product_list_view.display_mode";

function readStoredMode() {
    try {
        return window.localStorage.getItem(STORAGE_KEY) === "list" ? "list" : "grid";
    } catch {
        return "grid";
    }
}

patch(PosStore.prototype, {
    async setup() {
        this.productDisplayMode = readStoredMode();
        this.qtyRefreshing = false;
        return await super.setup(...arguments);
    },

    /**
     * @param {"grid"|"list"} mode
     */
    setProductDisplayMode(mode) {
        this.productDisplayMode = mode === "list" ? "list" : "grid";
        try {
            window.localStorage.setItem(STORAGE_KEY, this.productDisplayMode);
        } catch {
            // storage unavailable (private mode, etc.): keep the in-memory value
        }
    },

    /**
     * Storable products ("product" type) are the only ones with a meaningful
     * quantity on hand.
     */
    isStockTracked(product) {
        return product && product.type === "product";
    },

    formatQtyOnHand(product) {
        if (!this.isStockTracked(product)) {
            return "";
        }
        return this.env.utils.formatProductQty(product.qty_available || 0);
    },

    /**
     * Re-read qty_available from the server.
     * @param {number[]} [productIds] defaults to every loaded product
     */
    async refreshQtyAvailable(productIds) {
        const ids =
            productIds && productIds.length
                ? productIds
                : Object.values(this.db.product_by_id)
                      .filter((p) => this.isStockTracked(p))
                      .map((p) => p.id);
        if (!ids.length || this.qtyRefreshing) {
            return;
        }
        this.qtyRefreshing = true;
        try {
            const qtys = await this.orm.silent.call("pos.session", "get_pos_qty_available", [
                [this.pos_session.id],
                ids,
            ]);
            for (const [id, qty] of Object.entries(qtys)) {
                const product = this.db.get_product_by_id(parseInt(id));
                if (product) {
                    product.qty_available = qty;
                }
            }
        } catch {
            // offline: keep the last known figures
        } finally {
            this.qtyRefreshing = false;
        }
    },

    _after_flush_orders(orders) {
        const result = super._after_flush_orders(...arguments);
        const productIds = new Set();
        for (const order of orders) {
            for (const line of order.data?.lines || []) {
                const productId = line[2]?.product_id;
                if (productId) {
                    productIds.add(productId);
                }
            }
        }
        if (productIds.size) {
            this.refreshQtyAvailable([...productIds]);
        }
        return result;
    },
});
