{
    'name': 'POS Invoice Delivery Address',
    'version': '17.0.1.0.0',
    'category': 'Point of Sale',
    'summary': 'Choose a customer delivery address in the POS and print it on the invoice',
    'depends': ['point_of_sale', 'sale'],
    'data': [
        'views/pos_order_views.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'pos_invoice_delivery_address/static/src/js/order_patch.js',
            'pos_invoice_delivery_address/static/src/js/delivery_address_button.js',
            'pos_invoice_delivery_address/static/src/xml/delivery_address_button.xml',
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}
