# -*- coding: utf-8 -*-
{
    "name": "POS Product List View & Stock On Hand",
    "version": "17.0.1.0.0",
    "category": "Sales/Point of Sale",
    "summary": "Switch the POS product screen between grid and list view, "
               "and show quantity on hand on every product.",
    "description": """
POS Product List View & Stock On Hand
=====================================
* Grid / List toggle on the POS product screen (remembered per device).
* List view columns: Product name, Internal Reference, Price, Quantity on Hand
  (click a column header to sort).
* Quantity on hand badge on every product card in the grid view.
* Quantities are scoped to the warehouse of the POS operation type and are
  refreshed after each synced order, or on demand with the refresh button.
""",
    "author": "Custom",
    "license": "LGPL-3",
    "depends": ["point_of_sale"],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_product_list_view/static/src/app/**/*",
        ],
    },
    "installable": True,
    "application": False,
}
