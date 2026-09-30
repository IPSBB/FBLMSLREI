# Odoo 19 version of models/pos_order.py
#
# _order_fields() is gone from 18.0 onwards: the front-end no longer hand-builds
# an order dict, it writes to records through the POS data service. Declaring
# the fields in _load_pos_data_fields() is all that is needed for them to round
# trip between the browser and the server.
from odoo import api, fields, models


class PosOrder(models.Model):
    _inherit = "pos.order"

    customer_signature = fields.Binary(
        string="Customer Signature", attachment=True, copy=False,
    )
    customer_signature_name = fields.Char(string="Signed By", copy=False)

    @api.model
    def _load_pos_data_fields(self, config_id):
        fields_list = super()._load_pos_data_fields(config_id)
        return fields_list + ["customer_signature", "customer_signature_name"]

    def _prepare_invoice_vals(self):
        vals = super()._prepare_invoice_vals()
        if self.customer_signature:
            vals["customer_signature"] = self.customer_signature
            vals["customer_signature_name"] = self.customer_signature_name
        return vals
