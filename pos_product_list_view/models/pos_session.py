# -*- coding: utf-8 -*-
from odoo import api, models


class PosSession(models.Model):
    _inherit = "pos.session"

    def _pos_stock_context(self):
        """Context used to compute qty_available for this POS.

        Quantities are limited to the warehouse of the POS operation type, so
        each shop sees its own stock rather than the company-wide total.
        """
        self.ensure_one()
        ctx = {}
        warehouse = self.config_id.picking_type_id.warehouse_id
        if warehouse:
            ctx["warehouse"] = warehouse.id
        return ctx

    def _loader_params_product_product(self):
        params = super()._loader_params_product_product()
        fields = params["search_params"]["fields"]
        for fname in ("qty_available", "default_code", "type"):
            if fname not in fields:
                fields.append(fname)
        params["context"] = {**params.get("context", {}), **self._pos_stock_context()}
        return params

    def get_pos_qty_available(self, product_ids):
        """Return {product_id: qty_available} for the given products.

        Called from the POS front end to refresh the stock figures.
        """
        self.ensure_one()
        products = (
            self.env["product.product"]
            .with_context(**self._pos_stock_context())
            .browse(product_ids)
            .exists()
        )
        return {p.id: p.qty_available for p in products}
