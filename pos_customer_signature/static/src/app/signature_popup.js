/** @odoo-module **/

import { AbstractAwaitablePopup } from "@point_of_sale/app/popup/abstract_awaitable_popup";
import { _t } from "@web/core/l10n/translation";
import { useRef, useState, onMounted, onWillUnmount } from "@odoo/owl";

/**
 * A dependency-free signature pad.
 *
 * getPayload() returns { signature, name } where `signature` is a base64
 * PNG string (no data-uri prefix, ready for an Odoo Binary field) or false
 * when nothing was drawn.
 */
export class CustomerSignaturePopup extends AbstractAwaitablePopup {
    static template = "pos_customer_signature.CustomerSignaturePopup";
    static defaultProps = {
        title: _t("Customer Signature"),
        body: _t("Please sign in the box below to accept this invoice."),
        confirmText: _t("Accept"),
        cancelText: _t("Back"),
        askName: false,
        required: true,
    };

    setup() {
        super.setup();
        this.canvasRef = useRef("signatureCanvas");
        this.state = useState({ isEmpty: true, name: "" });
        this.drawing = false;
        this.ctx = null;
        this._onResize = this._resizeCanvas.bind(this);
        onMounted(() => {
            this._resizeCanvas();
            window.addEventListener("resize", this._onResize);
        });
        onWillUnmount(() => window.removeEventListener("resize", this._onResize));
    }

    /**
     * Size the backing store to the CSS size * devicePixelRatio so the stroke
     * is crisp on retina/tablet screens. Any existing drawing is preserved.
     */
    _resizeCanvas() {
        const canvas = this.canvasRef.el;
        if (!canvas) {
            return;
        }
        const previous = this.state.isEmpty ? null : canvas.toDataURL("image/png");
        const ratio = window.devicePixelRatio || 1;
        const rect = canvas.getBoundingClientRect();
        canvas.width = Math.max(1, Math.round(rect.width * ratio));
        canvas.height = Math.max(1, Math.round(rect.height * ratio));
        const ctx = canvas.getContext("2d");
        ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
        ctx.lineWidth = 2.2;
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        ctx.strokeStyle = "#000000";
        this.ctx = ctx;
        if (previous) {
            const img = new Image();
            img.onload = () => ctx.drawImage(img, 0, 0, rect.width, rect.height);
            img.src = previous;
        }
    }

    _pointFromEvent(ev) {
        const rect = this.canvasRef.el.getBoundingClientRect();
        return { x: ev.clientX - rect.left, y: ev.clientY - rect.top };
    }

    onPointerDown(ev) {
        ev.preventDefault();
        this.canvasRef.el.setPointerCapture?.(ev.pointerId);
        const { x, y } = this._pointFromEvent(ev);
        this.drawing = true;
        this.ctx.beginPath();
        this.ctx.moveTo(x, y);
        // A single tap should still register as a dot.
        this.ctx.lineTo(x + 0.01, y);
        this.ctx.stroke();
        this.state.isEmpty = false;
    }

    onPointerMove(ev) {
        if (!this.drawing) {
            return;
        }
        ev.preventDefault();
        const { x, y } = this._pointFromEvent(ev);
        this.ctx.lineTo(x, y);
        this.ctx.stroke();
    }

    onPointerUp(ev) {
        if (!this.drawing) {
            return;
        }
        this.drawing = false;
        this.ctx.closePath();
        this.canvasRef.el.releasePointerCapture?.(ev.pointerId);
    }

    clear() {
        const canvas = this.canvasRef.el;
        this.ctx.clearRect(0, 0, canvas.width, canvas.height);
        this.state.isEmpty = true;
    }

    get canConfirm() {
        return !this.props.required || !this.state.isEmpty;
    }

    async confirm() {
        if (!this.canConfirm) {
            return;
        }
        return super.confirm();
    }

    getPayload() {
        if (this.state.isEmpty) {
            return { signature: false, name: false };
        }
        return {
            signature: this.canvasRef.el.toDataURL("image/png").split(",")[1],
            name: this.state.name.trim() || false,
        };
    }
}
