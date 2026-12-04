from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget

from kivymd.app import MDApp
from kivymd.uix.button import MDButton, MDButtonText, MDIconButton
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog, MDDialogButton, MDDialogContentContainer, MDDialogHeadlineText
from kivymd.uix.divider import MDDivider
from kivymd.uix.label import MDLabel
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.textfield import MDFieldHintText, MDTextField

import database

GREEN_PRIMARY = (0.04, 0.56, 0.31, 1)
GREEN_DARK = (0.02, 0.39, 0.21, 1)
GREEN_SOFT = (0.88, 0.97, 0.92, 1)
WHITE = (1, 1, 1, 1)
BG_LIGHT = (0.95, 0.98, 0.96, 1)
TEXT_DARK = (0.08, 0.14, 0.11, 1)
TEXT_MUTED = (0.38, 0.46, 0.42, 1)
RED_DEBIT = (0.78, 0.16, 0.16, 1)


def fmt_npr(amount: float) -> str:
    return f"Rs. {float(amount):,.2f}"


class GreenBadge(BoxLayout):
    def __init__(self, text: str, bg_color=GREEN_SOFT, text_color=GREEN_DARK, **kwargs):
        super().__init__(orientation="horizontal", size_hint=(None, None), height=dp(26), padding=(dp(10), dp(2)), **kwargs)
        lbl = MDLabel(
            text=text,
            theme_text_color="Custom",
            text_color=text_color,
            font_style="Label",
            role="small",
            halign="center",
            valign="middle",
            size_hint=(None, 1),
        )
        lbl.bind(texture_size=lambda inst, val: setattr(inst, "width", val[0] + dp(4)))
        lbl.bind(width=lambda inst, val: setattr(self, "width", val + dp(20)))
        self.add_widget(lbl)
        with self.canvas.before:
            Color(*bg_color)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(13)])
        self.bind(pos=self._sync, size=self._sync)

    def _sync(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size


class TopHeaderBar(BoxLayout):
    def __init__(self, title: str, on_back=None, right_widget=None, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None, height=dp(58), padding=(dp(12), dp(6)), spacing=dp(8), **kwargs)
        with self.canvas.before:
            Color(*GREEN_PRIMARY)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[0, 0, dp(16), dp(16)])
        self.bind(pos=self._sync, size=self._sync)

        if on_back:
            btn = MDIconButton(icon="arrow-left", theme_icon_color="Custom", icon_color=WHITE, on_release=lambda *_: on_back())
            self.add_widget(btn)
        else:
            self.add_widget(MDIconButton(icon="shield-check", theme_icon_color="Custom", icon_color=WHITE))

        lbl = MDLabel(
            text=title,
            theme_text_color="Custom",
            text_color=WHITE,
            font_style="Title",
            role="medium",
            valign="middle",
        )
        self.add_widget(lbl)

        if right_widget:
            self.add_widget(right_widget)

    def _sync(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size


def make_field(hint: str, password: bool = False, digits_only: bool = False, text: str = "") -> MDTextField:
    tf = MDTextField(
        mode="outlined",
        password=password,
        text=text,
        size_hint_y=None,
        height=dp(52),
    )
    tf.add_widget(MDFieldHintText(text=hint))
    if digits_only:
        tf.input_filter = "int"
    return tf


def make_primary_button(label: str, on_click, bg=GREEN_PRIMARY) -> MDButton:
    btn = MDButton(
        style="filled",
        theme_bg_color="Custom",
        md_bg_color=bg,
        size_hint_y=None,
        height=dp(46),
        on_release=lambda *_: on_click(),
    )
    btn.add_widget(MDButtonText(text=label, theme_text_color="Custom", text_color=WHITE))
    return btn


def make_outline_button(label: str, on_click) -> MDButton:
    btn = MDButton(
        style="outlined",
        size_hint_y=None,
        height=dp(42),
        on_release=lambda *_: on_click(),
    )
    btn.add_widget(MDButtonText(text=label, theme_text_color="Custom", text_color=GREEN_DARK))
    return btn


class BaseWalletScreen(MDScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        with self.canvas.before:
            Color(*BG_LIGHT)
            self._bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[0])
        self.bind(pos=self._sync, size=self._sync)

    def _sync(self, *_):
        self._bg.pos = self.pos
        self._bg.size = self.size

    def on_enter_refresh(self):
        pass


class AuthScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("RAUHPAY  •  NPR Demo Wallet"))

        scroll = ScrollView(do_scroll_x=False)
        body = BoxLayout(orientation="vertical", size_hint_y=None, padding=dp(16), spacing=dp(14))
        body.bind(minimum_height=body.setter("height"))

        brand_card = MDCard(style="elevated", padding=dp(16), size_hint_y=None, height=dp(135), md_bg_color=WHITE)
        b_col = BoxLayout(orientation="vertical", spacing=dp(6))
        b_col.add_widget(GreenBadge("DEMO WALLET  •  NPR ONLY  •  NO REAL MONEY"))
        t1 = MDLabel(text="RAUHPAY", theme_text_color="Custom", text_color=GREEN_DARK, font_style="Headline", role="small")
        t2 = MDLabel(
            text="Local SQLite prototype inspired by Nepalese digital wallets. Starting demo balance: Rs. 25,000.00.",
            theme_text_color="Custom",
            text_color=TEXT_MUTED,
            font_style="Body",
            role="small",
        )
        b_col.add_widget(t1)
        b_col.add_widget(t2)
        brand_card.add_widget(b_col)
        body.add_widget(brand_card)

        login_card = MDCard(style="outlined", padding=dp(16), size_hint_y=None, height=dp(250), md_bg_color=WHITE)
        l_col = BoxLayout(orientation="vertical", spacing=dp(10))
        l_col.add_widget(MDLabel(text="Sign In to Demo Wallet", theme_text_color="Custom", text_color=TEXT_DARK, font_style="Title", role="small", size_hint_y=None, height=dp(26)))
        self.login_phone = make_field("Phone Number (Demo: 9800000000)", digits_only=True, text="9800000000")
        self.login_pin = make_field("4-Digit Wallet PIN (Demo: 1234)", password=True, digits_only=True, text="1234")
        l_col.add_widget(self.login_phone)
        l_col.add_widget(self.login_pin)
        l_col.add_widget(make_primary_button("Login to RAUHPAY", self._do_login))
        login_card.add_widget(l_col)
        body.add_widget(login_card)

        reg_card = MDCard(style="outlined", padding=dp(16), size_hint_y=None, height=dp(300), md_bg_color=WHITE)
        r_col = BoxLayout(orientation="vertical", spacing=dp(10))
        r_col.add_widget(MDLabel(text="Create New Demo Account (Rs. 25,000 Starter)", theme_text_color="Custom", text_color=TEXT_DARK, font_style="Title", role="small", size_hint_y=None, height=dp(26)))
        self.reg_name = make_field("Full Name")
        self.reg_phone = make_field("Mobile Number (Digits only)", digits_only=True)
        self.reg_pin = make_field("Set 4-Digit Wallet PIN", password=True, digits_only=True)
        r_col.add_widget(self.reg_name)
        r_col.add_widget(self.reg_phone)
        r_col.add_widget(self.reg_pin)
        r_col.add_widget(make_outline_button("Register Demo Account", self._do_register))
        reg_card.add_widget(r_col)
        body.add_widget(reg_card)

        info_lbl = MDLabel(
            text="Privacy & Safety: RAUHPAY never asks for banking passwords or OTPs. All balances and transactions are local simulations.",
            theme_text_color="Custom",
            text_color=TEXT_MUTED,
            font_style="Body",
            role="small",
            size_hint_y=None,
            height=dp(44),
        )
        body.add_widget(info_lbl)

        scroll.add_widget(body)
        root.add_widget(scroll)
        self.add_widget(root)

    def _do_login(self):
        ok, msg, user = database.authenticate_user(self.login_phone.text, self.login_pin.text)
        if not ok or not user:
            self.app_ref.show_alert("Login Failed", msg)
            return
        self.app_ref.set_current_user(user["id"])
        self.app_ref.go_to("dashboard")

    def _do_register(self):
        ok, msg = database.register_user(self.reg_name.text, self.reg_phone.text, self.reg_pin.text)
        if not ok:
            self.app_ref.show_alert("Registration Error", msg)
            return
        self.login_phone.text = self.reg_phone.text.strip()
        self.login_pin.text = self.reg_pin.text.strip()
        self.reg_name.text = ""
        self.reg_phone.text = ""
        self.reg_pin.text = ""
        self.app_ref.show_alert("Demo Account Created", msg)


class DashboardScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")

        notif_btn = MDIconButton(icon="bell-outline", theme_icon_color="Custom", icon_color=WHITE, on_release=lambda *_: self.app_ref.go_to("notifications"))
        prof_btn = MDIconButton(icon="account-circle-outline", theme_icon_color="Custom", icon_color=WHITE, on_release=lambda *_: self.app_ref.go_to("profile"))
        right_box = BoxLayout(orientation="horizontal", size_hint=(None, None), width=dp(92), height=dp(48))
        right_box.add_widget(notif_btn)
        right_box.add_widget(prof_btn)
        root.add_widget(TopHeaderBar("RAUHPAY Wallet", right_widget=right_box))

        scroll = ScrollView(do_scroll_x=False)
        body = BoxLayout(orientation="vertical", size_hint_y=None, padding=dp(14), spacing=dp(12))
        body.bind(minimum_height=body.setter("height"))

        bal_card = MDCard(style="elevated", padding=dp(16), size_hint_y=None, height=dp(170), md_bg_color=GREEN_PRIMARY)
        b_col = BoxLayout(orientation="vertical", spacing=dp(6))
        self.lbl_hello = MDLabel(text="Namaste, User", theme_text_color="Custom", text_color=GREEN_SOFT, font_style="Body", role="medium", size_hint_y=None, height=dp(22))
        self.lbl_balance = MDLabel(text="Rs. 25,000.00", theme_text_color="Custom", text_color=WHITE, font_style="Headline", role="large", size_hint_y=None, height=dp(42))
        self.lbl_wallet_id = MDLabel(text="Wallet ID: RHP-000000  •  NPR", theme_text_color="Custom", text_color=GREEN_SOFT, font_style="Body", role="small", size_hint_y=None, height=dp(22))
        b_col.add_widget(self.lbl_hello)
        b_col.add_widget(self.lbl_balance)
        b_col.add_widget(self.lbl_wallet_id)
        b_col.add_widget(GreenBadge("SIMULATED DEMO BALANCE • NO REAL MONEY", bg_color=GREEN_DARK, text_color=WHITE))
        bal_card.add_widget(b_col)
        body.add_widget(bal_card)

        body.add_widget(MDLabel(text="Quick Wallet Actions", theme_text_color="Custom", text_color=TEXT_DARK, font_style="Title", role="small", size_hint_y=None, height=dp(26)))
        grid = GridLayout(cols=3, spacing=dp(10), size_hint_y=None, height=dp(280))
        actions = [
            ("Add Money", "plus-circle", "add_money"),
            ("Send Money", "send", "send_money"),
            ("Receive QR", "qrcode", "receive_qr"),
            ("Scan QR", "qrcode-scan", "scan_qr"),
            ("Recharge", "cellphone", "recharge"),
            ("Pay Bills", "receipt-text-outline", "bills"),
            ("History", "history", "history"),
            ("PIN Setup", "lock-reset", "pin_settings"),
            ("Profile", "account-cog", "profile"),
        ]
        for title, icon, target in actions:
            card = MDCard(style="outlined", padding=dp(8), md_bg_color=WHITE, on_release=lambda _c, t=target: self.app_ref.go_to(t))
            c_box = BoxLayout(orientation="vertical", spacing=dp(4))
            c_box.add_widget(MDIconButton(icon=icon, theme_icon_color="Custom", icon_color=GREEN_PRIMARY, pos_hint={"center_x": 0.5}))
            c_box.add_widget(MDLabel(text=title, theme_text_color="Custom", text_color=TEXT_DARK, font_style="Label", role="medium", halign="center"))
            card.add_widget(c_box)
            grid.add_widget(card)
        body.add_widget(grid)

        body.add_widget(MDLabel(text="Recent Demo Activity", theme_text_color="Custom", text_color=TEXT_DARK, font_style="Title", role="small", size_hint_y=None, height=dp(26)))
        self.recent_box = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        self.recent_box.bind(minimum_height=self.recent_box.setter("height"))
        body.add_widget(self.recent_box)

        scroll.add_widget(body)
        root.add_widget(scroll)
        self.add_widget(root)

    def on_enter_refresh(self):
        user = self.app_ref.current_user
        if not user:
            return
        self.lbl_hello.text = f"Namaste, {user['full_name']}"
        self.lbl_balance.text = fmt_npr(user["balance"])
        self.lbl_wallet_id.text = f"Wallet ID: {user['wallet_id']}  •  Phone: {user['phone']}"

        self.recent_box.clear_widgets()
        txns = database.get_transactions(user["id"])[:4]
        for t in txns:
            row_card = MDCard(style="outlined", padding=dp(10), size_hint_y=None, height=dp(66), md_bg_color=WHITE, on_release=lambda _c, tr=t: self.app_ref.open_receipt(tr))
            r_layout = BoxLayout(orientation="horizontal")
            left = BoxLayout(orientation="vertical")
            left.add_widget(MDLabel(text=t["title"], theme_text_color="Custom", text_color=TEXT_DARK, font_style="Body", role="medium"))
            left.add_widget(MDLabel(text=f"{t['txn_ref']} • {t['created_at'][:16]}", theme_text_color="Custom", text_color=TEXT_MUTED, font_style="Label", role="small"))
            sign = "+" if t["direction"] == "CREDIT" else "-"
            amt_color = GREEN_DARK if t["direction"] == "CREDIT" else RED_DEBIT
            right = MDLabel(text=f"{sign}{fmt_npr(t['amount'])}", theme_text_color="Custom", text_color=amt_color, font_style="Title", role="small", halign="right", valign="middle")
            r_layout.add_widget(left)
            r_layout.add_widget(right)
            row_card.add_widget(r_layout)
            self.recent_box.add_widget(row_card)


class AddMoneyScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("Demo Add Money (NPR)", on_back=lambda: self.app_ref.go_to("dashboard")))

        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(GreenBadge("SIMULATED TOP-UP • NO BANK PASSWORDS OR OTPs"))
        self.source_field = make_field("Demo Source (e.g., Linked Demo Bank / Cash Test)", text="Linked Demo Bank (Simulated)")
        self.amount_field = make_field("Amount in NPR (Rs.)", digits_only=True)
        self.note_field = make_field("Optional Note")
        box.add_widget(self.source_field)
        box.add_widget(self.amount_field)
        box.add_widget(self.note_field)

        presets = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(40))
        for val in ("500", "1000", "5000"):
            b = make_outline_button(f"+Rs. {val}", lambda v=val: setattr(self.amount_field, "text", v))
            presets.add_widget(b)
        box.add_widget(presets)

        box.add_widget(make_primary_button("Add Demo Money (NPR)", self._submit))
        box.add_widget(Widget())
        root.add_widget(box)
        self.add_widget(root)

    def _submit(self):
        user = self.app_ref.current_user
        if not user:
            return
        try:
            amt = float(self.amount_field.text.strip())
        except ValueError:
            self.app_ref.show_alert("Invalid Amount", "Please enter a valid number in NPR.")
            return
        ok, msg, txn = database.perform_transaction(
            user_id=user["id"],
            category="Demo Add Money",
            title="Demo Wallet Top-Up",
            counterparty=self.source_field.text.strip() or "Demo Top-Up Source",
            amount=amt,
            direction="CREDIT",
            note=self.note_field.text,
        )
        if not ok:
            self.app_ref.show_alert("Could Not Add Money", msg)
            return
        self.amount_field.text = ""
        self.note_field.text = ""
        self.app_ref.refresh_user()
        self.app_ref.open_receipt(txn)


class SendMoneyScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("Demo Send Money (NPR)", on_back=lambda: self.app_ref.go_to("dashboard")))

        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(GreenBadge("SIMULATED TRANSFER • DEDUCTS DEMO BALANCE ONLY"))
        self.recipient_field = make_field("Recipient Name / Phone / Wallet ID", digits_only=False)
        self.amount_field = make_field("Amount in NPR (Rs.)", digits_only=True)
        self.note_field = make_field("Remarks / Note (Optional)")
        box.add_widget(self.recipient_field)
        box.add_widget(self.amount_field)
        box.add_widget(self.note_field)
        box.add_widget(make_primary_button("Send Demo NPR", self._submit))
        box.add_widget(Widget())
        root.add_widget(box)
        self.add_widget(root)

    def _submit(self):
        user = self.app_ref.current_user
        if not user:
            return
        rec = self.recipient_field.text.strip()
        if not rec:
            self.app_ref.show_alert("Missing Recipient", "Enter a recipient name, phone, or wallet ID.")
            return
        try:
            amt = float(self.amount_field.text.strip())
        except ValueError:
            self.app_ref.show_alert("Invalid Amount", "Enter a valid NPR amount.")
            return
        ok, msg, txn = database.perform_transaction(
            user_id=user["id"],
            category="Demo Send Money",
            title=f"Demo Transfer to {rec}",
            counterparty=rec,
            amount=amt,
            direction="DEBIT",
            note=self.note_field.text,
        )
        if not ok:
            self.app_ref.show_alert("Transfer Failed", msg)
            return
        self.recipient_field.text = ""
        self.amount_field.text = ""
        self.note_field.text = ""
        self.app_ref.refresh_user()
        self.app_ref.open_receipt(txn)


class ReceiveQRScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("Receive Money QR (Demo)", on_back=lambda: self.app_ref.go_to("dashboard")))

        box = BoxLayout(orientation="vertical", padding=dp(20), spacing=dp(14))
        card = MDCard(style="elevated", padding=dp(20), size_hint_y=None, height=dp(300), md_bg_color=WHITE)
        c_box = BoxLayout(orientation="vertical", spacing=dp(8))
        c_box.add_widget(GreenBadge("DEMO RECEIVE QR • FOR TESTING ONLY"))
        c_box.add_widget(MDIconButton(icon="qrcode", theme_icon_color="Custom", icon_color=GREEN_DARK, icon_size=dp(96), pos_hint={"center_x": 0.5}))
        self.qr_payload_lbl = MDLabel(text="RAUHPAY|RHP-000000|NPR", theme_text_color="Custom", text_color=TEXT_DARK, font_style="Title", role="small", halign="center")
        self.qr_sub_lbl = MDLabel(text="Share this demo QR code to test receiving NPR.", theme_text_color="Custom", text_color=TEXT_MUTED, font_style="Body", role="small", halign="center")
        c_box.add_widget(self.qr_payload_lbl)
        c_box.add_widget(self.qr_sub_lbl)
        card.add_widget(c_box)
        box.add_widget(card)

        box.add_widget(make_primary_button("Simulate Incoming Demo Rs. 500", self._sim_receive))
        box.add_widget(Widget())
        root.add_widget(box)
        self.add_widget(root)

    def on_enter_refresh(self):
        u = self.app_ref.current_user
        if u:
            self.qr_payload_lbl.text = f"RAUHPAY | {u['wallet_id']} | NPR"
            self.qr_sub_lbl.text = f"Account: {u['full_name']} ({u['phone']})"

    def _sim_receive(self):
        u = self.app_ref.current_user
        if not u:
            return
        ok, msg, txn = database.perform_transaction(
            user_id=u["id"],
            category="Receive QR Demo",
            title="Simulated QR Receive",
            counterparty="Demo QR Sender",
            amount=500.0,
            direction="CREDIT",
            note="Simulated incoming QR payment in RAUHPAY.",
        )
        if ok:
            self.app_ref.refresh_user()
            self.app_ref.open_receipt(txn)


class ScanQRScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("QR Scanner Demo (NPR)", on_back=lambda: self.app_ref.go_to("dashboard")))

        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(GreenBadge("SIMULATED QR SCANNER • NO CAMERA HARDWARE REQUIRED"))
        self.qr_input = make_field("Scanned / Sample QR Payload", text="RHP-MERCHANT-KTM | Himal Cafe Demo")
        self.amt_input = make_field("Pay Amount in NPR (Rs.)", digits_only=True, text="250")
        box.add_widget(self.qr_input)
        box.add_widget(self.amt_input)

        samples = BoxLayout(orientation="horizontal", spacing=dp(8), size_hint_y=None, height=dp(40))
        samples.add_widget(make_outline_button("Sample: Cafe", lambda: setattr(self.qr_input, "text", "RHP-MERCHANT-01 | Himal Cafe Demo")))
        samples.add_widget(make_outline_button("Sample: Bookshop", lambda: setattr(self.qr_input, "text", "RHP-MERCHANT-02 | Valley Books Demo")))
        box.add_widget(samples)

        box.add_widget(make_primary_button("Confirm Demo QR Payment", self._pay_qr))
        box.add_widget(Widget())
        root.add_widget(box)
        self.add_widget(root)

    def _pay_qr(self):
        u = self.app_ref.current_user
        if not u:
            return
        try:
            amt = float(self.amt_input.text.strip())
        except ValueError:
            self.app_ref.show_alert("Invalid Amount", "Enter a valid NPR amount.")
            return
        merchant = self.qr_input.text.strip() or "Demo QR Merchant"
        ok, msg, txn = database.perform_transaction(
            user_id=u["id"],
            category="QR Payment Demo",
            title=f"QR Pay: {merchant}",
            counterparty=merchant,
            amount=amt,
            direction="DEBIT",
            note="Simulated QR scan payment.",
        )
        if not ok:
            self.app_ref.show_alert("QR Payment Failed", msg)
            return
        self.app_ref.refresh_user()
        self.app_ref.open_receipt(txn)


class RechargeScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("Mobile Recharge Demo (NPR)", on_back=lambda: self.app_ref.go_to("dashboard")))

        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(GreenBadge("DEMO RECHARGE • NTC / NCELL / SMARTCELL SIMULATION"))
        self.operator = "Nepal Telecom (NTC)"
        op_row = BoxLayout(orientation="horizontal", spacing=dp(6), size_hint_y=None, height=dp(40))
        for name in ("NTC", "Ncell", "SmartCell"):
            op_row.add_widget(make_outline_button(name, lambda n=name: self._set_op(n)))
        box.add_widget(op_row)
        self.op_lbl = MDLabel(text="Selected Operator: Nepal Telecom (NTC)", theme_text_color="Custom", text_color=GREEN_DARK, font_style="Label", role="large", size_hint_y=None, height=dp(24))
        box.add_widget(self.op_lbl)
        self.phone_in = make_field("Mobile Number to Recharge", digits_only=True)
        self.amt_in = make_field("Recharge Amount in NPR (Rs.)", digits_only=True, text="100")
        box.add_widget(self.phone_in)
        box.add_widget(self.amt_in)
        box.add_widget(make_primary_button("Complete Demo Recharge", self._do_recharge))
        box.add_widget(Widget())
        root.add_widget(box)
        self.add_widget(root)

    def _set_op(self, short_name):
        mapping = {"NTC": "Nepal Telecom (NTC)", "Ncell": "Ncell Axiata", "SmartCell": "Smart Telecom"}
        self.operator = mapping.get(short_name, short_name)
        self.op_lbl.text = f"Selected Operator: {self.operator}"

    def _do_recharge(self):
        u = self.app_ref.current_user
        if not u:
            return
        mob = self.phone_in.text.strip()
        if not mob:
            self.app_ref.show_alert("Missing Number", "Enter a mobile number.")
            return
        try:
            amt = float(self.amt_in.text.strip())
        except ValueError:
            self.app_ref.show_alert("Invalid Amount", "Enter a valid NPR amount.")
            return
        ok, msg, txn = database.perform_transaction(
            user_id=u["id"],
            category="Mobile Recharge",
            title=f"{self.operator} Top-Up",
            counterparty=f"{mob} ({self.operator})",
            amount=amt,
            direction="DEBIT",
            note="Simulated mobile recharge demo.",
        )
        if not ok:
            self.app_ref.show_alert("Recharge Failed", msg)
            return
        self.phone_in.text = ""
        self.app_ref.refresh_user()
        self.app_ref.open_receipt(txn)


class BillsScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("Bill Payments Demo (NPR)", on_back=lambda: self.app_ref.go_to("dashboard")))

        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(GreenBadge("DEMO UTILITY BILLS • SIMULATED PAYMENT"))
        self.biller = "NEA Electricity (Demo)"
        b_row = BoxLayout(orientation="horizontal", spacing=dp(6), size_hint_y=None, height=dp(40))
        for b in ("NEA", "Khanepani", "Internet"):
            b_row.add_widget(make_outline_button(b, lambda x=b: self._set_biller(x)))
        box.add_widget(b_row)
        self.biller_lbl = MDLabel(text="Selected Biller: NEA Electricity (Demo)", theme_text_color="Custom", text_color=GREEN_DARK, font_style="Label", role="large", size_hint_y=None, height=dp(24))
        box.add_widget(self.biller_lbl)
        self.cust_in = make_field("Customer / Consumer ID")
        self.amt_in = make_field("Bill Amount in NPR (Rs.)", digits_only=True, text="850")
        box.add_widget(self.cust_in)
        box.add_widget(self.amt_in)
        box.add_widget(make_primary_button("Pay Demo Bill (NPR)", self._pay_bill))
        box.add_widget(Widget())
        root.add_widget(box)
        self.add_widget(root)

    def _set_biller(self, short_name):
        mapping = {
            "NEA": "NEA Electricity (Demo)",
            "Khanepani": "KUKL / Khanepani (Demo)",
            "Internet": "ISP Fiber Internet (Demo)",
        }
        self.biller = mapping.get(short_name, short_name)
        self.biller_lbl.text = f"Selected Biller: {self.biller}"

    def _pay_bill(self):
        u = self.app_ref.current_user
        if not u:
            return
        cid = self.cust_in.text.strip()
        if not cid:
            self.app_ref.show_alert("Missing ID", "Enter a consumer or customer ID.")
            return
        try:
            amt = float(self.amt_in.text.strip())
        except ValueError:
            self.app_ref.show_alert("Invalid Amount", "Enter a valid NPR bill amount.")
            return
        ok, msg, txn = database.perform_transaction(
            user_id=u["id"],
            category="Bill Payment",
            title=self.biller,
            counterparty=f"ID: {cid} ({self.biller})",
            amount=amt,
            direction="DEBIT",
            note="Simulated utility bill payment.",
        )
        if not ok:
            self.app_ref.show_alert("Bill Payment Failed", msg)
            return
        self.cust_in.text = ""
        self.app_ref.refresh_user()
        self.app_ref.open_receipt(txn)


class HistoryScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("Transaction History", on_back=lambda: self.app_ref.go_to("dashboard")))
        self.scroll = ScrollView(do_scroll_x=False)
        self.list_box = BoxLayout(orientation="vertical", size_hint_y=None, padding=dp(14), spacing=dp(10))
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        self.scroll.add_widget(self.list_box)
        root.add_widget(self.scroll)
        self.add_widget(root)

    def on_enter_refresh(self):
        u = self.app_ref.current_user
        if not u:
            return
        self.list_box.clear_widgets()
        for t in database.get_transactions(u["id"]):
            card = MDCard(style="outlined", padding=dp(12), size_hint_y=None, height=dp(84), md_bg_color=WHITE, on_release=lambda _c, tr=t: self.app_ref.open_receipt(tr))
            row = BoxLayout(orientation="horizontal")
            left = BoxLayout(orientation="vertical", spacing=dp(2))
            left.add_widget(MDLabel(text=t["title"], theme_text_color="Custom", text_color=TEXT_DARK, font_style="Title", role="small"))
            left.add_widget(MDLabel(text=f"{t['counterparty']}", theme_text_color="Custom", text_color=TEXT_MUTED, font_style="Body", role="small"))
            left.add_widget(MDLabel(text=f"{t['txn_ref']} • {t['created_at']}", theme_text_color="Custom", text_color=TEXT_MUTED, font_style="Label", role="small"))
            sign = "+" if t["direction"] == "CREDIT" else "-"
            col = GREEN_DARK if t["direction"] == "CREDIT" else RED_DEBIT
            right = BoxLayout(orientation="vertical", size_hint_x=0.45)
            right.add_widget(MDLabel(text=f"{sign}{fmt_npr(t['amount'])}", theme_text_color="Custom", text_color=col, font_style="Title", role="small", halign="right"))
            right.add_widget(MDLabel(text="DEMO", theme_text_color="Custom", text_color=GREEN_DARK, font_style="Label", role="small", halign="right"))
            row.add_widget(left)
            row.add_widget(right)
            card.add_widget(row)
            self.list_box.add_widget(card)


class ReceiptScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("Demo Transaction Receipt", on_back=lambda: self.app_ref.go_to("history")))

        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        card = MDCard(style="elevated", padding=dp(18), size_hint_y=None, height=dp(340), md_bg_color=WHITE)
        self.r_col = BoxLayout(orientation="vertical", spacing=dp(8))
        card.add_widget(self.r_col)
        box.add_widget(card)
        box.add_widget(make_primary_button("Back to Wallet Dashboard", lambda: self.app_ref.go_to("dashboard")))
        box.add_widget(Widget())
        root.add_widget(box)
        self.add_widget(root)

    def show_receipt(self, txn: dict):
        self.r_col.clear_widgets()
        self.r_col.add_widget(GreenBadge("SIMULATED RECEIPT • NOT A REAL FINANCIAL DOCUMENT"))
        self.r_col.add_widget(MDLabel(text=fmt_npr(txn["amount"]), theme_text_color="Custom", text_color=GREEN_DARK, font_style="Headline", role="medium"))
        self.r_col.add_widget(MDDivider())
        lines = [
            f"Reference: {txn['txn_ref']}",
            f"Type: {txn['category']} ({txn['direction']})",
            f"Title: {txn['title']}",
            f"Counterparty: {txn['counterparty']}",
            f"Status: {txn['status']}",
            f"Date/Time: {txn['created_at']}",
            f"Note: {txn['note']}",
        ]
        for line in lines:
            self.r_col.add_widget(MDLabel(text=line, theme_text_color="Custom", text_color=TEXT_DARK, font_style="Body", role="small"))


class NotificationsScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("Notifications", on_back=lambda: self.app_ref.go_to("dashboard")))
        self.scroll = ScrollView(do_scroll_x=False)
        self.box = BoxLayout(orientation="vertical", size_hint_y=None, padding=dp(14), spacing=dp(10))
        self.box.bind(minimum_height=self.box.setter("height"))
        self.scroll.add_widget(self.box)
        root.add_widget(self.scroll)
        self.add_widget(root)

    def on_enter_refresh(self):
        u = self.app_ref.current_user
        if not u:
            return
        database.mark_all_notifications_read(u["id"])
        self.box.clear_widgets()
        for n in database.get_notifications(u["id"]):
            card = MDCard(style="outlined", padding=dp(12), size_hint_y=None, height=dp(82), md_bg_color=WHITE)
            col = BoxLayout(orientation="vertical", spacing=dp(4))
            col.add_widget(MDLabel(text=n["title"], theme_text_color="Custom", text_color=GREEN_DARK, font_style="Title", role="small"))
            col.add_widget(MDLabel(text=n["message"], theme_text_color="Custom", text_color=TEXT_DARK, font_style="Body", role="small"))
            col.add_widget(MDLabel(text=n["created_at"], theme_text_color="Custom", text_color=TEXT_MUTED, font_style="Label", role="small"))
            card.add_widget(col)
            self.box.add_widget(card)


class PinSettingsScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("Wallet PIN Settings", on_back=lambda: self.app_ref.go_to("dashboard")))

        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        box.add_widget(GreenBadge("LOCAL 4-DIGIT DEMO PIN • NO OTP OR BANK PIN"))
        self.old_pin = make_field("Current 4-Digit PIN", password=True, digits_only=True)
        self.new_pin = make_field("New 4-Digit PIN", password=True, digits_only=True)
        box.add_widget(self.old_pin)
        box.add_widget(self.new_pin)
        box.add_widget(make_primary_button("Update 4-Digit PIN", self._update_pin))
        box.add_widget(Widget())
        root.add_widget(box)
        self.add_widget(root)

    def _update_pin(self):
        u = self.app_ref.current_user
        if not u:
            return
        ok, msg = database.change_pin(u["id"], self.old_pin.text, self.new_pin.text)
        if not ok:
            self.app_ref.show_alert("PIN Update Failed", msg)
            return
        self.old_pin.text = ""
        self.new_pin.text = ""
        self.app_ref.show_alert("PIN Updated", msg)


class ProfileScreen(BaseWalletScreen):
    def __init__(self, app_ref, **kwargs):
        super().__init__(app_ref, **kwargs)
        root = BoxLayout(orientation="vertical")
        root.add_widget(TopHeaderBar("RAUHPAY Profile", on_back=lambda: self.app_ref.go_to("dashboard")))

        box = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        card = MDCard(style="elevated", padding=dp(16), size_hint_y=None, height=dp(220), md_bg_color=WHITE)
        self.p_col = BoxLayout(orientation="vertical", spacing=dp(6))
        card.add_widget(self.p_col)
        box.add_widget(card)

        box.add_widget(make_outline_button("Change 4-Digit PIN", lambda: self.app_ref.go_to("pin_settings")))
        box.add_widget(make_primary_button("Logout", self._logout, bg=GREEN_DARK))
        box.add_widget(Widget())
        root.add_widget(box)
        self.add_widget(root)

    def on_enter_refresh(self):
        u = self.app_ref.current_user
        if not u:
            return
        self.p_col.clear_widgets()
        self.p_col.add_widget(GreenBadge("DEMO ACCOUNT • NPR CURRENCY ONLY"))
        self.p_col.add_widget(MDLabel(text=f"Name: {u['full_name']}", theme_text_color="Custom", text_color=TEXT_DARK, font_style="Title", role="small"))
        self.p_col.add_widget(MDLabel(text=f"Phone: {u['phone']}", theme_text_color="Custom", text_color=TEXT_DARK, font_style="Body", role="medium"))
        self.p_col.add_widget(MDLabel(text=f"Wallet ID: {u['wallet_id']}", theme_text_color="Custom", text_color=GREEN_DARK, font_style="Body", role="medium"))
        self.p_col.add_widget(MDLabel(text=f"Demo Balance: {fmt_npr(u['balance'])}", theme_text_color="Custom", text_color=TEXT_DARK, font_style="Body", role="medium"))
        self.p_col.add_widget(MDLabel(text="Disclaimer: All simulated balances and transactions are local demos only.", theme_text_color="Custom", text_color=TEXT_MUTED, font_style="Label", role="small"))

    def _logout(self):
        self.app_ref.current_user = None
        self.app_ref.go_to("auth")


class RauhpPayApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_user = None
        self.dialog = None

    def build(self):
        self.title = "RAUHPAY"
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Green"
        database.init_db()

        self.sm = MDScreenManager()
        screens = {
            "auth": AuthScreen(self, name="auth"),
            "dashboard": DashboardScreen(self, name="dashboard"),
            "add_money": AddMoneyScreen(self, name="add_money"),
            "send_money": SendMoneyScreen(self, name="send_money"),
            "receive_qr": ReceiveQRScreen(self, name="receive_qr"),
            "scan_qr": ScanQRScreen(self, name="scan_qr"),
            "recharge": RechargeScreen(self, name="recharge"),
            "bills": BillsScreen(self, name="bills"),
            "history": HistoryScreen(self, name="history"),
            "receipt": ReceiptScreen(self, name="receipt"),
            "notifications": NotificationsScreen(self, name="notifications"),
            "pin_settings": PinSettingsScreen(self, name="pin_settings"),
            "profile": ProfileScreen(self, name="profile"),
        }
        for sc in screens.values():
            self.sm.add_widget(sc)
        return self.sm

    def set_current_user(self, user_id: int):
        self.current_user = database.get_user_by_id(user_id)

    def refresh_user(self):
        if self.current_user:
            self.current_user = database.get_user_by_id(self.current_user["id"])

    def go_to(self, screen_name: str):
        self.refresh_user()
        self.sm.current = screen_name
        cur_sc = self.sm.get_screen(screen_name)
        if hasattr(cur_sc, "on_enter_refresh"):
            cur_sc.on_enter_refresh()

    def open_receipt(self, txn: dict | None):
        if not txn:
            return
        self.sm.current = "receipt"
        rec_sc = self.sm.get_screen("receipt")
        rec_sc.show_receipt(txn)

    def show_alert(self, title: str, message: str):
        if self.dialog:
            self.dialog.dismiss()
        ok_btn = MDDialogButton(on_release=lambda *_: self.dialog.dismiss())
        ok_btn.add_widget(MDButtonText(text="OK"))
        self.dialog = MDDialog(
            MDDialogHeadlineText(text=title),
            MDDialogContentContainer(
                MDLabel(text=message, theme_text_color="Custom", text_color=TEXT_DARK, font_style="Body", role="medium"),
                orientation="vertical",
                padding=(dp(12), dp(8)),
            ),
            buttons=[ok_btn],
        )
        self.dialog.open()


if __name__ == "__main__":
    RauhpPayApp().run()
