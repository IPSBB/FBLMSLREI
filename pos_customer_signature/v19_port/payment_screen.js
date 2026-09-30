/** @odoo-module **/
/*
 * Odoo 19 version of static/src/overrides/payment_screen/payment_screen.js
 *
 * Differences from v17:
 *   - this.popup (the "popup" service) is gone; dialogs go through
 *     makeAwaitable(this.dialog, Component, props), which resolves to the
 *     payload or to undefined when the dialog is dismissed.
 *   - order accessors are camelCase (getPartner) and to_invoice is a plain
 *     field on the order record rather than is_to_invoice().
 *
 * VERIFY THE IMPORT PATH on your exact 19.0 checkout - makeAwaitable lives in
 * "@point_of_sale/app/store/make_awaitable_dialog" on 18.0 and has moved
 * under app/utils/ in later branches. grep for "make_awaitable_dialog".
 */

import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { makeAwaitable } from "@point_of_sale/app/store/make_awaitable_dialog";
import { CustomerSignaturePopup } from "@pos_customer_signature/app/signature_popup";
import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";

patch(PaymentScreen.prototype, {
    async validateOrder(isForceValidate) {
        const order = this.currentOrder;
        const config = this.pos.config;

        const needsSignature =
            config.ask_customer_signature &&
            order.to_invoice &&
            !order.customer_signature &&
            order.getPartner();

        if (needsSignature) {
            const payload = await makeAwaitable(this.dialog, CustomerSignaturePopup, {
                title: _t("Customer Signature"),
                body: _t("Please sign below to accept invoice %s.", order.name),
                askName: config.ask_customer_signature_name,
                required: config.require_customer_signature,
            });
            if (!payload) {
                return; // dismissed - stay on the payment screen
            }
            order.customer_signature = payload.signature;
            order.customer_signature_name = payload.name;
        }

        return super.validateOrder(...arguments);
    },
});
