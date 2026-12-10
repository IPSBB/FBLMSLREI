/** @odoo-module */

import { patch } from "@web/core/utils/patch";
import { useState } from "@odoo/owl";
import { ProductsWidget } from "@point_of_sale/app/screens/product_screen/product_list/product_list";

patch(ProductsWidget.prototype, {
    setup() {
        super.setup(...arguments);
        this.listSort = useState({ field: "display_name", asc: true });
    },

    get isListView() {
        return this.pos.productDisplayMode === "list";
    },

    get sortedProductsForList() {
        const { field, asc } = this.listSort;
        const products = [...this.productsToDisplay];
        if (field === "display_name") {
            return asc ? products : products.reverse();
        }
        const dir = asc ? 1 : -1;
        const value = (p) => {
            switch (field) {
                case "default_code":
                    return p.default_code || "";
                case "lst_price":
                    return p.get_display_price ? p.get_display_price() : p.lst_price || 0;
                case "qty_available":
                    return this.pos.isStockTracked(p) ? p.qty_available || 0 : -Infinity;
            }
            return "";
        };
        return products.sort((a, b) => {
            const va = value(a);
            const vb = value(b);
            if (typeof va === "string") {
                return dir * va.localeCompare(vb) || a.display_name.localeCompare(b.display_name);
            }
            return dir * (va - vb) || a.display_name.localeCompare(b.display_name);
        });
    },

    sortListBy(field) {
        if (this.listSort.field === field) {
            this.listSort.asc = !this.listSort.asc;
        } else {
            this.listSort.field = field;
            this.listSort.asc = true;
        }
    },

    sortIcon(field) {
        if (this.listSort.field !== field) {
            return "fa-sort opacity-25";
        }
        return this.listSort.asc ? "fa-sort-asc" : "fa-sort-desc";
    },

    qtyClass(product) {
        if (!this.pos.isStockTracked(product)) {
            return "text-muted";
        }
        return (product.qty_available || 0) <= 0 ? "text-danger fw-bold" : "text-success fw-bold";
    },

    async onRefreshQty() {
        await this.pos.refreshQtyAvailable();
    },
});
