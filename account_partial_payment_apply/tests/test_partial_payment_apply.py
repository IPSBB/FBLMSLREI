from odoo.exceptions import ValidationError
from odoo.tests import tagged
from odoo.tests.common import Form

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestPartialPaymentApply(AccountTestInvoicingCommon):

    def _payment_on_account(self, amount):
        payment = self.env["account.payment"].create({
            "payment_type": "inbound",
            "partner_type": "customer",
            "partner_id": self.partner_a.id,
            "amount": amount,
            "journal_id": self.company_data["default_journal_bank"].id,
        })
        payment.action_post()
        return payment

    def _invoice(self, amount):
        return self.init_invoice("out_invoice", partner=self.partner_a, amounts=[amount], post=True)

    def _rec_line(self, payment):
        return payment.line_ids.filtered(lambda l: l.account_id.account_type == "asset_receivable")

    def _apply(self, invoice, line, amount=None):
        action = invoice.action_open_partial_payment_wizard(line.id)
        wiz_form = Form(self.env[action["res_model"]].with_context(action["context"]))
        if amount is not None:
            wiz_form.amount = amount
        wizard = wiz_form.save()
        wizard.action_apply()
        return wizard

    def test_partial_then_reuse_residual(self):
        payment = self._payment_on_account(1000.0)
        line = self._rec_line(payment)
        inv1 = self._invoice(600.0)
        inv2 = self._invoice(500.0)

        # Apply only 250 of the 1000 to invoice 1
        self._apply(inv1, line, 250.0)
        self.assertAlmostEqual(inv1.amount_residual, 350.0)
        self.assertEqual(inv1.payment_state, "partial")
        self.assertAlmostEqual(line.amount_residual, -750.0)
        self.assertFalse(line.reconciled)

        # Residual is still offered as an outstanding credit on invoice 2
        widget = inv2.invoice_outstanding_credits_debits_widget
        self.assertIn(line.id, [c["id"] for c in widget["content"]])
        self.assertAlmostEqual(
            [c for c in widget["content"] if c["id"] == line.id][0]["amount"], 750.0
        )

        # Apply 500 more to invoice 2 -> fully paid, 250 still left on account
        self._apply(inv2, line, 500.0)
        self.assertAlmostEqual(inv2.amount_residual, 0.0)
        self.assertIn(inv2.payment_state, ("paid", "in_payment"))
        self.assertAlmostEqual(line.amount_residual, -250.0)

        # Back to invoice 1: default amount = min(250 available, 350 due)
        action = inv1.action_open_partial_payment_wizard(line.id)
        wiz = Form(self.env[action["res_model"]].with_context(action["context"])).save()
        self.assertAlmostEqual(wiz.amount, 250.0)
        wiz.action_apply()
        self.assertAlmostEqual(inv1.amount_residual, 100.0)
        self.assertTrue(line.reconciled)

    def test_default_amount_and_limits(self):
        payment = self._payment_on_account(300.0)
        line = self._rec_line(payment)
        inv = self._invoice(1000.0)

        action = inv.action_open_partial_payment_wizard(line.id)
        wiz = Form(self.env[action["res_model"]].with_context(action["context"])).save()
        self.assertAlmostEqual(wiz.amount, 300.0)
        self.assertAlmostEqual(wiz.available_amount, 300.0)

        wiz.amount = 400.0
        with self.assertRaises(ValidationError):
            wiz.action_apply()
        wiz.amount = 0.0
        with self.assertRaises(ValidationError):
            wiz.action_apply()

    def test_unreconcile_restores_residual(self):
        payment = self._payment_on_account(1000.0)
        line = self._rec_line(payment)
        inv = self._invoice(600.0)
        self._apply(inv, line, 200.0)
        partial = line.matched_debit_ids
        self.assertEqual(len(partial), 1)
        self.assertAlmostEqual(partial.amount, 200.0)
        inv.js_remove_outstanding_partial(partial.id)
        self.assertAlmostEqual(line.amount_residual, -1000.0)
        self.assertAlmostEqual(inv.amount_residual, 600.0)

    def test_foreign_currency_invoice(self):
        """Payment in company currency, invoice in a foreign currency."""
        foreign = self.currency_data["currency"]
        payment = self._payment_on_account(1000.0)
        line = self._rec_line(payment)
        inv = self.init_invoice(
            "out_invoice", partner=self.partner_a, amounts=[600.0], post=True, currency=foreign,
        )
        action = inv.action_open_partial_payment_wizard(line.id)
        wiz = Form(self.env[action["res_model"]].with_context(action["context"])).save()
        available = wiz.available_amount
        self.assertTrue(available > 0)
        wiz.amount = 100.0
        wiz.action_apply()
        self.assertAlmostEqual(inv.amount_residual, 500.0, places=1)
        self.assertFalse(line.reconciled)
        self.assertTrue(abs(line.amount_residual) < 1000.0)
        # Rest still usable
        self.assertIn(line.id, [c["id"] for c in inv.invoice_outstanding_credits_debits_widget["content"]])
