from odoo import fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    customer_signature = fields.Binary(
        string="Customer Signature",
        attachment=True,
        copy=False,
        help="Signature captured from the customer at the point of sale.",
    )
    customer_signature_name = fields.Char(
        string="Signed By",
        copy=False,
    )
