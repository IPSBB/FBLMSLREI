from odoo import api, fields, models


class PosOrder(models.Model):
    _inherit = "pos.order"

    customer_signature = fields.Binary(
        string="Customer Signature",
        attachment=True,
        copy=False,
        help="Signature drawn by the customer on the payment screen.",
    )
    customer_signature_name = fields.Char(
        string="Signed By",
        copy=False,
        help="Name typed by the customer next to the signature.",
    )

    @api.model
    def _order_fields(self, ui_order):
        """Map the extra keys pushed by the POS front-end onto the record."""
        res = super()._order_fields(ui_order)
        res["customer_signature"] = ui_order.get("customer_signature") or False
        res["customer_signature_name"] = ui_order.get("customer_signature_name") or False
        return res

    def _prepare_invoice_vals(self):
        """Copy the signature onto the invoice created from this POS order."""
        vals = super()._prepare_invoice_vals()
        if self.customer_signature:
            vals["customer_signature"] = self.customer_signature
            vals["customer_signature_name"] = self.customer_signature_name
        return vals
