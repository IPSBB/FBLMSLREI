from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    pos_ask_customer_signature = fields.Boolean(
        related="pos_config_id.ask_customer_signature",
        readonly=False,
    )
    pos_require_customer_signature = fields.Boolean(
        related="pos_config_id.require_customer_signature",
        readonly=False,
    )
    pos_ask_customer_signature_name = fields.Boolean(
        related="pos_config_id.ask_customer_signature_name",
        readonly=False,
    )
