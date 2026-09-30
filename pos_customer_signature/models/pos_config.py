from odoo import fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    ask_customer_signature = fields.Boolean(
        string="Ask Customer Signature",
        default=True,
        help="Prompt the customer for a signature when an order is validated "
             "with the Invoice option enabled.",
    )
    require_customer_signature = fields.Boolean(
        string="Signature Mandatory",
        default=True,
        help="If enabled, the invoiced order cannot be validated until the "
             "customer has signed. If disabled, the cashier may skip the pad.",
    )
    ask_customer_signature_name = fields.Boolean(
        string="Ask Signer Name",
        default=False,
        help="Also ask the customer to type their name under the signature.",
    )
