# POS Customer Signature on Invoice (Odoo 17)

Captures a handwritten customer signature on the POS payment screen when the
order's **Invoice** toggle is on, stores it on the POS order, copies it to the
generated invoice, and prints it under the totals block of the invoice PDF.

The signature pad is a plain HTML `<canvas>` with pointer events — no
jSignature, no SignaturePad, no CDN. That is deliberate: it is the part of the
module least likely to break on a version bump.

## Install

1. Drop `pos_customer_signature/` into your addons path.
2. Restart Odoo with `-u base` or just update the apps list.
3. Apps → search "POS Customer Signature" → Install.
4. Point of Sale → Configuration → Settings → *Interface* section:
   - **Ask Customer Signature** — master switch, per POS config.
   - **Signature mandatory** — off lets the cashier accept an empty pad.
   - **Ask signer name** — adds a name field under the pad.
5. Close and reopen the POS session so the new `pos.config` fields load.

## Flow

`PaymentScreen.validateOrder()` is patched. If the order is to be invoiced,
has a customer, and has no signature yet, the pad opens. Confirm stores the
base64 PNG on the front-end order; `export_as_JSON()` ships it to the server;
`_order_fields()` writes it to `pos.order.customer_signature`;
`_prepare_invoice_vals()` copies it onto the `account.move`; the QWeb inherit
in `report/invoice_report_templates.xml` renders it.

Cancelling the pad aborts validation and leaves the order on the payment
screen — nothing is charged.

## Moving the signature on the invoice

`report/invoice_report_templates.xml` targets `//div[@id='total']`. Swap the
xpath for one of these if you want it elsewhere:

| Target | Position |
| --- | --- |
| `//div[@id='total']` | under the totals (default) |
| `//div[@name='comment']` | next to the terms & conditions |
| `//p[@name='payment_communication']` | above the payment reference |

---

# Porting to Odoo 19

Short version: the Python and the report are essentially unchanged. The POS
JavaScript needs rewriting, because Odoo 18 replaced the entire POS front-end
data layer and popup system and 19 kept that architecture.

Ready-made 19 versions of the three files that change are in `v19_port/`.

| Piece | v17 | v19 | Effort |
| --- | --- | --- | --- |
| `account.move` fields | as written | identical | none |
| Invoice QWeb inherit | as written | identical | none |
| `pos.config` fields + settings view | as written | identical | none |
| `pos.order` fields | as written | identical | none |
| Order → server transport | `_order_fields()` | `_load_pos_data_fields()` | small |
| `_prepare_invoice_vals()` | as written | identical | none |
| Front-end order patch | patch `Order` in `app/store/models`, override `export_as_JSON` / `init_from_JSON` | **delete the file** — relational models sync declared fields automatically | removal |
| Signature popup | `AbstractAwaitablePopup` + `.popup` div | OWL `Component` + `<Dialog/>` | rewrite shell, keep canvas code |
| Popup invocation | `this.popup.add(Popup, props)` → `{confirmed, payload}` | `makeAwaitable(this.dialog, Popup, props)` → payload or `undefined` | small |
| Order accessors | `order.is_to_invoice()`, `order.get_partner()` | `order.to_invoice`, `order.getPartner()` | rename |
| Canvas drawing logic | — | unchanged | none |
| SCSS | unchanged, but the `.customer-signature-popup` class now comes from `Dialog`'s `contentClass` | small |

Realistically: a couple of hours, most of it spent confirming import paths
against your actual 19.0 source tree rather than writing logic.

## Things to check against your 19.0 checkout

- `makeAwaitable` import path. It is
  `@point_of_sale/app/store/make_awaitable_dialog` on 18.0 and has been moved
  under `app/utils/` on later branches. `grep -r make_awaitable_dialog` in
  `addons/point_of_sale/static/src` settles it in seconds.
- Whether `PaymentScreen` still lives at
  `@point_of_sale/app/screens/payment_screen/payment_screen`.
- Whether the payment-screen validation hook is still called `validateOrder`.
- `pos_interface_section` as the settings xpath anchor — settings blocks get
  reshuffled between versions more often than anything else here.

## Known limitations

- The signature is stored as a full-size PNG with a transparent background. If
  you need a white background for a printer that renders transparency as black,
  fill the canvas before exporting in `getPayload()`.
- Offline orders keep the signature in the browser's POS storage until the
  session syncs, same as any other order data.
- Refunds do not carry the original signature; `copy=False` is set on purpose.
- Only the customer invoice report is patched, not the POS receipt.
