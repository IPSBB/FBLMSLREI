import math

from odoo import models


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    def _prepare_reconciliation_plan(self, plan, amls_values_map, shadowed_aml_values=None):
        """Limit the residual of the chosen outstanding line before Odoo builds the
        partial reconciliation, so only the amount picked in the wizard is applied.

        The cap is passed in the context under 'partial_payment_cap':
            {'line_id': int, 'amount_residual': float, 'amount_residual_currency': float}

        Everything else (exchange differences, cash basis taxes, matching numbers,
        payment state) keeps going through Odoo's standard reconciliation engine.
        """
        cap = self.env.context.get("partial_payment_cap")
        if cap and not cap.get("consumed"):
            for aml, values in amls_values_map.items():
                if aml.id != cap["line_id"]:
                    continue
                for key in ("amount_residual", "amount_residual_currency"):
                    current = values[key]
                    limit = abs(cap[key])
                    if abs(current) > limit:
                        values[key] = math.copysign(limit, current)
                # Apply once only: nested reconciliations triggered afterwards
                # (exchange difference entries, ...) must use real residuals.
                cap["consumed"] = True
        return super()._prepare_reconciliation_plan(
            plan, amls_values_map, shadowed_aml_values=shadowed_aml_values
        )
