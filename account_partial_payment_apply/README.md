# Partial Payment Apply (Odoo 17)

When an invoice or bill has **Outstanding credits / debits** and you click **Add**,
a dialog opens instead of applying the whole amount at once:

| Field | Meaning |
|---|---|
| Available on Payment | What is still unused on that payment (in the invoice currency) |
| Invoice Amount Due | Current balance of the invoice |
| **Amount to Apply** | Pre-filled with the maximum possible. Change it to apply less |
| Left on Payment After / Left Due on Invoice After | Live preview |

Buttons: **Apply** (uses your amount), **Apply Maximum** (standard Odoo behaviour), **Cancel**.

The unused part stays open on the customer's account and shows up again under
"Outstanding credits" on their other invoices, so you can apply it later.
Removing a payment from an invoice (the ⓘ icon → Unreconcile) gives the amount back to the payment.

## How it works
- A JS patch on the standard `payment` widget (`AccountPaymentField.assignOutstandingCredit`)
  opens the wizard `account.partial.payment.wizard`.
- The wizard calls Odoo's own `js_assign_outstanding_line`, passing a cap in the context.
- `account.move.line._prepare_reconciliation_plan` limits the payment line's residual to that cap
  before Odoo builds the partial reconciliation. Exchange differences, cash-basis taxes,
  matching numbers and payment states are all handled by Odoo's standard engine.

## Install
1. Copy the `account_partial_payment_apply` folder into your custom addons path.
2. Restart Odoo, Apps → Update Apps List, search "Partial Payment Apply", Install.
3. Hard-refresh the browser (Ctrl+Shift+R) so the new JS loads.

Access: users in *Accounting / Billing* (`account.group_account_invoice`) or above.

## Tests
```
odoo-bin -d <db> -u account_partial_payment_apply --test-tags /account_partial_payment_apply --stop-after-init
```
