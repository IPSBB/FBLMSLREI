from odoo import api, fields, models


class PosOrder(models.Model):
    _inherit = 'pos.order'

    partner_shipping_id = fields.Many2one(
        'res.partner',
        string='Delivery Address',
        copy=False,
    )

    @api.model
    def _order_fields(self, ui_order):
        vals = super()._order_fields(ui_order)
        vals['partner_shipping_id'] = ui_order.get('partner_shipping_id') or False
        return vals

    def _prepare_invoice_vals(self):
        vals = super()._prepare_invoice_vals()
        # Empty when nothing was chosen, so the invoice only shows the invoice address.
        # An explicit False also stops Sales auto-filling a default delivery contact.
        vals['partner_shipping_id'] = self.partner_shipping_id.id or False
        return vals
