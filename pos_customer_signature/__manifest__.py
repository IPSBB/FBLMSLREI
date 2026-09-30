{
    "name": "POS Customer Signature on Invoice",
    "version": "17.0.1.0.0",
    "category": "Sales/Point of Sale",
    "summary": "Capture a customer signature at POS checkout when the order is invoiced, "
               "and print it on the customer invoice.",
    "description": """
POS Customer Signature
======================

When the cashier validates a POS order that has the **Invoice** option ticked,
a signature pad pops up on the payment screen. The customer signs with a finger
or a stylus, the drawing is stored on the POS order, copied onto the generated
invoice (account.move), and rendered at the bottom of the invoice PDF.

* No external JS library - the pad is a plain HTML canvas.
* Signature is only requested when the order is actually to be invoiced.
* The pop-up can be made optional per POS config (Settings > Point of Sale).
""",
    "author": "",
    "license": "LGPL-3",
    "depends": ["point_of_sale", "account"],
    "data": [
        "views/res_config_settings_views.xml",
        "views/pos_order_views.xml",
        "views/account_move_views.xml",
        "report/invoice_report_templates.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_customer_signature/static/src/**/*",
        ],
    },
    "installable": True,
    "application": False,
    "auto_install": False,
}
