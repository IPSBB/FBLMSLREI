from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class AccountPartialPaymentWizard(models.TransientModel):
    _name = "account.partial.payment.wizard"
    _description = "Apply part of an outstanding payment to an invoice"

    move_id = fields.Many2one("account.move", string="Invoice", required=True, readonly=True)
    line_id = fields.Many2one("account.move.line", string="Payment Line", required=True, readonly=True)
    company_id = fields.Many2one(related="move_id.company_id")
    partner_id = fields.Many2one(related="move_id.partner_id", string="Partner")
    currency_id = fields.Many2one(related="move_id.currency_id", string="Currency")

    payment_ref = fields.Char(string="Payment", compute="_compute_payment_info")
    payment_date = fields.Date(related="line_id.date", string="Payment Date")
    available_amount = fields.Monetary(
        string="Available on Payment", compute="_compute_payment_info", currency_field="currency_id",
        help="Unused amount left on this payment, expressed in the invoice currency.",
    )
    invoice_residual = fields.Monetary(
        related="move_id.amount_residual", string="Invoice Amount Due", currency_field="currency_id",
    )
    amount = fields.Monetary(string="Amount to Apply", currency_field="currency_id", required=True)
    remaining_payment = fields.Monetary(
        string="Left on Payment After", compute="_compute_remaining", currency_field="currency_id",
    )
    remaining_invoice = fields.Monetary(
        string="Left Due on Invoice After", compute="_compute_remaining", currency_field="currency_id",
    )

    # -------------------------------------------------------------------------
    # Helpers
    # -------------------------------------------------------------------------

    @api.model
    def _get_line_available_amount(self, move, line):
        """Same conversion as the standard outstanding credits widget
        (account.move._compute_payments_widget_to_reconcile_info)."""
        if line.currency_id == move.currency_id:
            return abs(line.amount_residual_currency)
        return line.company_currency_id._convert(
            abs(line.amount_residual), move.currency_id, move.company_id, line.date,
        )

    # -------------------------------------------------------------------------
    # Defaults / computes
    # -------------------------------------------------------------------------

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        move = self.env["account.move"].browse(res.get("move_id"))
        line = self.env["account.move.line"].browse(res.get("line_id"))
        if move and line and "amount" in fields_list:
            available = self._get_line_available_amount(move, line)
            res["amount"] = min(available, move.amount_residual)
        return res

    @api.depends("move_id", "line_id")
    def _compute_payment_info(self):
        for wiz in self:
            line = wiz.line_id
            wiz.payment_ref = line.ref or line.move_id.name if line else False
            wiz.available_amount = (
                self._get_line_available_amount(wiz.move_id, line) if line and wiz.move_id else 0.0
            )

    @api.depends("amount", "available_amount", "invoice_residual")
    def _compute_remaining(self):
        for wiz in self:
            wiz.remaining_payment = wiz.available_amount - wiz.amount
            wiz.remaining_invoice = wiz.invoice_residual - wiz.amount

    # -------------------------------------------------------------------------
    # Actions
    # -------------------------------------------------------------------------

    def action_apply_full(self):
        """Apply as much as possible (standard Odoo behaviour)."""
        self.ensure_one()
        self.amount = min(self.available_amount, self.invoice_residual)
        return self.action_apply()

    def action_apply(self):
        self.ensure_one()
        move, line, currency = self.move_id, self.line_id, self.currency_id

        if move.state != "posted":
            raise UserError(_("The invoice must be posted."))
        if line.reconciled or line.parent_state != "posted":
            raise UserError(_("This payment is no longer available. Please reload the invoice."))
        if currency.compare_amounts(self.amount, 0.0) <= 0:
            raise ValidationError(_("The amount to apply must be greater than zero."))

        available = self._get_line_available_amount(move, line)
        if currency.compare_amounts(self.amount, available) > 0:
            raise ValidationError(_(
                "You cannot apply more than what is left on the payment (%s).",
                currency.format(available),
            ))
        if currency.compare_amounts(self.amount, move.amount_residual) > 0:
            raise ValidationError(_(
                "You cannot apply more than the amount due on the invoice (%s).",
                currency.format(move.amount_residual),
            ))

        if currency.compare_amounts(self.amount, available) == 0:
            # Using the whole payment: standard behaviour, no cap needed.
            move.js_assign_outstanding_line(line.id)
        else:
            move.with_context(
                partial_payment_cap=self._prepare_cap(move, line, self.amount)
            ).js_assign_outstanding_line(line.id)

        return {"type": "ir.actions.act_window_close"}

    @api.model
    def _prepare_cap(self, move, line, amount):
        """Convert the amount typed in the invoice currency into the maximum residual
        (company currency + line currency) that may be consumed on the payment line."""
        company_currency = line.company_currency_id
        abs_residual = abs(line.amount_residual)
        abs_residual_curr = abs(line.amount_residual_currency)

        if line.currency_id == move.currency_id:
            cap_currency = amount
            ratio = amount / abs_residual_curr if abs_residual_curr else 0.0
            cap_balance = company_currency.round(abs_residual * ratio)
        else:
            cap_balance = move.currency_id._convert(amount, company_currency, move.company_id, line.date)
            ratio = cap_balance / abs_residual if abs_residual else 0.0
            cap_currency = line.currency_id.round(abs_residual_curr * ratio)

        return {
            "line_id": line.id,
            "amount_residual": cap_balance,
            "amount_residual_currency": cap_currency,
        }
