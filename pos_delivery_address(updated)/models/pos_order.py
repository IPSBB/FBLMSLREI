from odoo import api, fields, models


class PosOrder(models.Model):
    _inherit = 'pos.order'

    partner_shipping_id = fields.Many2one(
        'res.partner',
        string='Delivery Address',
        domain="[('parent_id', '=', partner_id), ('type', '=', 'delivery')]",
    )

    @api.model
    def _order_fields(self, ui_order):
        vals = super()._order_fields(ui_order)
        vals['partner_shipping_id'] = ui_order.get('partner_shipping_id') or False
        return vals

    def _prepare_invoice_vals(self):
        vals = super()._prepare_invoice_vals()
        # Leave it empty when nothing was selected so the invoice report only prints
        # the invoice address (explicit False stops the sale module auto-filling it)
        vals['partner_shipping_id'] = self.partner_shipping_id.id or False
        return vals
