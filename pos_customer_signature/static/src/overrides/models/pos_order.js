/** @odoo-module **/

import { Order } from "@point_of_sale/app/store/models";
import { patch } from "@web/core/utils/patch";

patch(Order.prototype, {
    setup() {
        super.setup(...arguments);
        this.customer_signature = this.customer_signature || null;
        this.customer_signature_name = this.customer_signature_name || null;
    },

    init_from_JSON(json) {
        super.init_from_JSON(...arguments);
        this.customer_signature = json.customer_signature || null;
        this.customer_signature_name = json.customer_signature_name || null;
    },

    export_as_JSON() {
        const json = super.export_as_JSON(...arguments);
        json.customer_signature = this.customer_signature;
        json.customer_signature_name = this.customer_signature_name;
        return json;
    },

    set_customer_signature(signature, name) {
        this.customer_signature = signature || null;
        this.customer_signature_name = name || null;
    },

    get_customer_signature() {
        return this.customer_signature;
    },
});
