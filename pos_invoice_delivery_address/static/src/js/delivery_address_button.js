/** @odoo-module */
import { Component } from "@odoo/owl";
import { usePos } from "@point_of_sale/app/store/pos_hook";
import { useService } from "@web/core/utils/hooks";
import { _t } from "@web/core/l10n/translation";
import { ProductScreen } from "@point_of_sale/app/screens/product_screen/product_screen";
import { SelectionPopup } from "@point_of_sale/app/utils/input_popups/selection_popup";
import { ErrorPopup } from "@point_of_sale/app/errors/popups/error_popup";

export class InvoiceDeliveryAddressButton extends Component {
    static template = "pos_invoice_delivery_address.InvoiceDeliveryAddressButton";

    setup() {
        this.pos = usePos();
        this.popup = useService("popup");
        this.orm = useService("orm");
    }

    get currentOrder() {
        return this.pos.get_order();
    }

    async click() {
        const order = this.currentOrder;
        const partner = order.get_partner();
        if (!partner) {
            return this.popup.add(ErrorPopup, {
                title: _t("No customer"),
                body: _t("Select a customer before choosing a delivery address."),
            });
        }
        const addresses = await this.orm.searchRead(
            "res.partner",
            [["parent_id", "=", partner.id], ["type", "=", "delivery"]],
            ["id", "display_name", "contact_address_complete"]
        );
        if (!addresses.length) {
            return this.popup.add(ErrorPopup, {
                title: _t("No delivery addresses"),
                body: _t("This customer has no delivery address contacts."),
            });
        }
        const list = [
            {
                id: "none",
                label: _t("None (invoice address only)"),
                isSelected: !order.partner_shipping,
                item: null,
            },
            ...addresses.map((a) => ({
                id: a.id,
                label: `${a.display_name} - ${a.contact_address_complete || ""}`,
                isSelected: !!order.partner_shipping && order.partner_shipping.id === a.id,
                item: a,
            })),
        ];
        const { confirmed, payload } = await this.popup.add(SelectionPopup, {
            title: _t("Delivery Address"),
            list,
        });
        if (confirmed) {
            order.set_partner_shipping(payload);
        }
    }
}

ProductScreen.addControlButton({
    component: InvoiceDeliveryAddressButton,
    condition: () => true,
});
