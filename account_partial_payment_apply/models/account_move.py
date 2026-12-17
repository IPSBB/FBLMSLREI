from odoo import _, models
from odoo.exceptions import UserError


class AccountMove(models.Model):
    _inherit = "account.move"

    def action_open_partial_payment_wizard(self, line_id):
        """Called by the patched 'payment' widget when the user clicks "Add" on an
        outstanding credit/debit. Opens the dialog to choose the amount to apply."""
        self.ensure_one()
        line = self.env["account.move.line"].browse(line_id).exists()
        if not line:
            raise UserError(_("This payment line no longer exists. Please reload the page."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Apply Payment"),
            "res_model": "account.partial.payment.wizard",
            "view_mode": "form",
            "views": [(False, "form")],
            "target": "new",
            "context": {
                "default_move_id": self.id,
                "default_line_id": line.id,
            },
        }
