/** @odoo-module **/

import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { CustomerSignaturePopup } from "@pos_customer_signature/app/signature_popup";
import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";

patch(PaymentScreen.prototype, {
    /**
     * Ask for the customer signature just before the order is validated,
     * but only when the order is actually going to be invoiced.
     */
    async validateOrder(isForceValidate) {
        const order = this.currentOrder;
        const config = this.pos.config;

        const needsSignature =
            config.ask_customer_signature &&
            order.is_to_invoice() &&
            !order.get_customer_signature();

        if (needsSignature) {
            // An invoiced order always needs a customer. Let the standard
            // validation raise that first rather than popping the pad open
            // on an order that is going to be refused anyway.
            if (!order.get_partner()) {
                return super.validateOrder(...arguments);
            }

            const { confirmed, payload } = await this.popup.add(CustomerSignaturePopup, {
                title: _t("Customer Signature"),
                body: _t("Please sign below to accept invoice %s.", order.name),
                askName: config.ask_customer_signature_name,
                required: config.require_customer_signature,
            });

            if (!confirmed) {
                // Cashier backed out: leave the order on the payment screen.
                return;
            }
            order.set_customer_signature(payload.signature, payload.name);
        }

        return super.validateOrder(...arguments);
    },
});
