/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { AccountPaymentField } from "@account/components/account_payment_field/account_payment_field";

patch(AccountPaymentField.prototype, {
    /**
     * Instead of reconciling the full outstanding amount right away, open a dialog
     * where the user picks how much of the payment to apply to this invoice.
     */
    async assignOutstandingCredit(moveId, id) {
        const action = await this.orm.call(
            this.props.record.resModel,
            "action_open_partial_payment_wizard",
            [moveId, id],
            {}
        );
        await this.action.doAction(action, {
            onClose: async () => {
                await this.props.record.model.root.load();
            },
        });
    },
});
