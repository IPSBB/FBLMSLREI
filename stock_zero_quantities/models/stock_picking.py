from odoo import _, models
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    def action_zero_all_quantities(self):
        for picking in self:
            if picking.picking_type_code != 'incoming':
                raise UserError(_("This action is only available on receipts."))
            if picking.state in ('done', 'cancel'):
                raise UserError(_(
                    "You cannot change quantities on a receipt that is done or cancelled."
                ))
            moves = picking.move_ids.filtered(lambda m: m.state not in ('done', 'cancel'))
            # Setting quantity to 0 removes the reserved move lines,
            # same as clearing the Quantity field by hand on each row.
            for move in moves:
                move.quantity = 0
            moves.write({'picked': False})
        return True
