{
    "name": "Partial Payment Apply",
    "version": "17.0.1.0.0",
    "summary": "Choose how much of an outstanding payment/credit to apply to an invoice",
    "description": """
When you click "Add" on an outstanding credit/payment from an invoice or bill,
a dialog opens where you choose the amount to apply. The unused residual stays
open on the payment (on account) and can be applied to other invoices later.
    """,
    "category": "Accounting/Accounting",
    "author": "Custom",
    "license": "LGPL-3",
    "depends": ["account"],
    "data": [
        "security/ir.model.access.csv",
        "wizard/partial_payment_wizard_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "account_partial_payment_apply/static/src/js/account_payment_field_patch.js",
        ],
    },
    "installable": True,
    "application": False,
}
