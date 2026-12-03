/** @odoo-module */
import { Order } from "@point_of_sale/app/store/models";
import { patch } from "@web/core/utils/patch";

patch(Order.prototype, {
    setup() {
        super.setup(...arguments);
        if (this.partner_shipping === undefined) {
            this.partner_shipping = false; // {id, name} or false
        }
    },
    set_partner(partner) {
        const current = this.get_partner();
        if (this.partner_shipping && (!partner || !current || current.id !== partner.id)) {
            this.partner_shipping = false;
        }
        super.set_partner(...arguments);
    },
    set_partner_shipping(address) {
        this.partner_shipping = address ? { id: address.id, name: address.display_name } : false;
    },
    export_as_JSON() {
        const json = super.export_as_JSON(...arguments);
        json.partner_shipping_id = this.partner_shipping ? this.partner_shipping.id : false;
        json.partner_shipping_name = this.partner_shipping ? this.partner_shipping.name : false;
        return json;
    },
    init_from_JSON(json) {
        super.init_from_JSON(...arguments);
        this.partner_shipping = json.partner_shipping_id
            ? { id: json.partner_shipping_id, name: json.partner_shipping_name }
            : false;
    },
});
