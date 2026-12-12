import hashlib
import json
import os
import ssl
import urllib.request

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Line, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

Window.clearcolor = (0.03, 0.03, 0.05, 1)

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
XRP_B58 = "rpshnaf39wBUDNEGHJKLM4PQRST7VWXYZ2bcdeCg65jkm8oFqi1tuvAxyz"

WORDS = [
    "abandon", "ability", "able", "about", "above", "absent", "absorb", "abstract",
    "absurd", "abuse", "access", "accident", "account", "accuse", "achieve", "acid",
    "acoustic", "acquire", "across", "act", "action", "actor", "actress", "actual",
    "adapt", "add", "addict", "address", "adjust", "admit", "adult", "advance",
    "advice", "aerobic", "affair", "afford", "afraid", "again", "age", "agent",
    "agree", "ahead", "aim", "air", "airport", "aisle", "alarm", "album",
    "alcohol", "alert", "alien", "all", "alley", "allow", "almost", "alone",
    "alpha", "already", "also", "alter", "always", "amateur", "amazing", "among",
    "amount", "amused", "analyst", "anchor", "ancient", "anger", "angle", "angry",
    "animal", "ankle", "announce", "annual", "another", "answer", "antenna", "antique",
    "anxiety", "any", "apart", "apology", "appear", "apple", "approve", "april",
    "arch", "arctic", "area", "arena", "argue", "arm", "armed", "armor",
    "army", "around", "arrange", "arrest", "arrive", "arrow", "art", "artefact",
    "artist", "artwork", "ask", "aspect", "assault", "asset", "assist", "assume",
    "asthma", "athlete", "atom", "attack", "attend", "attitude", "attract", "auction",
    "audit", "august", "aunt", "author", "auto", "autumn", "average", "avocado",
    "avoid", "awake", "aware", "away", "awesome", "awful", "awkward", "axis",
    "baby", "bachelor", "bacon", "badge", "bag", "balance", "balcony", "ball",
    "bamboo", "banana", "banner", "bar", "barely", "bargain", "barrel", "base",
    "basic", "basket", "battle", "beach", "bean", "beauty", "because", "become",
    "beef", "before", "begin", "behave", "behind", "believe", "below", "belt",
    "bench", "benefit", "best", "betray", "better", "between", "beyond", "bicycle",
    "bid", "bike", "bind", "biology", "bird", "birth", "bitter", "black",
    "blade", "blame", "blanket", "blast", "bleak", "bless", "blind", "blood",
    "blossom", "blouse", "blue", "blur", "blush", "board", "boat", "body",
]


def style_btn(btn, rgba):
    btn.background_normal = ""
    btn.background_down = ""
    btn.background_color = (0, 0, 0, 0)
    btn.color = (1, 1, 1, 1)
    btn.bold = True

    def _draw(*_):
        btn.canvas.before.clear()
        with btn.canvas.before:
            Color(*rgba)
            Rectangle(pos=btn.pos, size=btn.size)
            Color(1, 1, 1, 0.25)
            Line(rectangle=(btn.x, btn.y, btn.width, btn.height), width=1.1)

    btn.bind(pos=_draw, size=_draw)
    _draw()


def style_box(box, border_rgba):
    box.background_color = (0.08, 0.08, 0.11, 1)
    box.foreground_color = (1, 1, 1, 1)
    box.cursor_color = (1, 1, 1, 1)
    box.hint_text_color = (0.65, 0.65, 0.7, 1)

    def _draw(*_):
        box.canvas.after.clear()
        with box.canvas.after:
            Color(*border_rgba)
            Line(rectangle=(box.x, box.y, box.width, box.height), width=1.0)

    box.bind(pos=_draw, size=_draw)
    _draw()


def open_url(url, data=None, headers=None, timeout=5):
    hdrs = {"User-Agent": "Mozilla/5.0 (Linux; Android 14)"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as r:
            return r.read().decode("utf-8", errors="replace")
    except Exception:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl._create_unverified_context()) as r:
            return r.read().decode("utf-8", errors="replace")


def query_balance(addr: str) -> str:
    a = addr.strip()
    if not a:
        return "Adres girilmedi"
    try:
        if a.startswith("0x"):
            payload = json.dumps({"jsonrpc": "2.0", "method": "eth_getBalance", "params": [a, "latest"], "id": 1}).encode()
            data = json.loads(open_url("https://ethereum-rpc.publicnode.com", data=payload, headers={"Content-Type": "application/json"}))
            return f"{int(data.get('result', '0x0'), 16) / 1e18:.6f} ETH"
        if a.startswith("T"):
            data = json.loads(open_url(f"https://api.trongrid.io/v1/accounts/{a}"))
            acc = data.get("data", [])
            sun = acc[0].get("balance", 0) if acc else 0
            return f"{sun / 1e6:.6f} TRX"
        if a.startswith("r"):
            payload = json.dumps({"method": "account_info", "params": [{"account": a, "ledger_index": "validated"}]}).encode()
            data = json.loads(open_url("https://xrplcluster.com", data=payload, headers={"Content-Type": "application/json"}))
            res = data.get("result", {})
            if res.get("error") == "actNotFound":
                return "0.000000 XRP"
            return f"{int(res.get('account_data', {}).get('Balance', 0)) / 1e6:.6f} XRP"
        data = json.loads(open_url(f"https://blockstream.info/api/address/{a}"))
        funded = data.get("chain_stats", {}).get("funded_txo_sum", 0)
        spent = data.get("chain_stats", {}).get("spent_txo_sum", 0)
        txs = data.get("chain_stats", {}).get("tx_count", 0)
        return f"{(funded - spent) / 1e8:.8f} BTC (Tx: {txs})"
    except Exception as e:
        return f"Sorgu hatasi ({type(e).__name__})"


def _b58(b: bytes, alpha: str) -> str:
    n = int.from_bytes(b, "big")
    out = []
    while n > 0:
        n, r = divmod(n, 58)
        out.append(alpha[r])
    pad = 0
    for ch in b:
        if ch == 0:
            pad += 1
        else:
            break
    return (alpha[0] * pad) + "".join(reversed(out))


def _b58check(payload: bytes, alpha: str = B58) -> str:
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    return _b58(payload + chk, alpha)


def _pt_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and y1 != y2:
        return None
    m = ((3 * x1 * x1) * pow(2 * y1, -1, P) if x1 == x2 else (y2 - y1) * pow(x2 - x1, -1, P)) % P
    x3 = (m * m - x1 - x2) % P
    y3 = (m * (x1 - x3) - y1) % P
    return (x3, y3)


def _mul(k: int):
    res = None
    add = (Gx, Gy)
    while k:
        if k & 1:
            res = _pt_add(res, add)
        add = _pt_add(add, add)
        k >>= 1
    return res


def gen_candidate_seed() -> tuple:
    raw = os.urandom(16)
    bits = bin(int.from_bytes(raw, "big"))[2:].zfill(128)
    cs = bin(int.from_bytes(hashlib.sha256(raw).digest(), "big"))[2:].zfill(256)[:4]
    full = bits + cs
    phrase = " ".join(WORDS[int(full[i * 11 : (i + 1) * 11], 2) % len(WORDS)] for i in range(12))
    priv_hex = hashlib.sha256(phrase.encode()).hexdigest()
    x, y = _mul(int(priv_hex, 16))
    comp = (b"\x02" if y % 2 == 0 else b"\x03") + x.to_bytes(32, "big")
    h160 = hashlib.new("ripemd160", hashlib.sha256(comp).digest()).digest()
    btc = _b58check(b"\x00" + h160)
    xrp = _b58check(b"\x00" + h160, XRP_B58)
    return phrase, btc, xrp


class AddrSeedHunterApp(App):
    def build(self):
        self.tries = 0
        self.ev = None
        self.target_bal = ""

        root = BoxLayout(orientation="vertical", padding=12, spacing=8)
        root.add_widget(Label(text="Addr & Seed Hunter v1.0", color=(1, 1, 1, 1), size_hint_y=None, height="34dp", font_size="17sp", bold=True))

        self.addr_in = TextInput(text="", hint_text="Hedef adresi buraya yaz (BTC / ETH / TRX / XRP)...", multiline=False, size_hint_y=None, height="42dp", font_size="13sp")
        style_box(self.addr_in, (0.2, 0.65, 0.95, 0.9))
        root.add_widget(self.addr_in)

        row = BoxLayout(size_hint_y=None, height="46dp", spacing=8)
        b_check = Button(text="Bakiye Sor", font_size="13sp")
        style_btn(b_check, (0.12, 0.42, 0.72, 1))
        b_check.bind(on_press=self.check_only)

        b_hunt = Button(text="Seed Dene", font_size="13sp")
        style_btn(b_hunt, (0.12, 0.56, 0.28, 1))
        b_hunt.bind(on_press=self.start_hunt)

        b_stop = Button(text="Durdur", font_size="13sp")
        style_btn(b_stop, (0.68, 0.16, 0.16, 1))
        b_stop.bind(on_press=self.stop_hunt)

        row.add_widget(b_check)
        row.add_widget(b_hunt)
        row.add_widget(b_stop)
        root.add_widget(row)

        self.status = Label(text="Hazir | Deneme: 0", color=(1, 1, 1, 1), size_hint_y=None, height="28dp", font_size="13sp", bold=True)
        root.add_widget(self.status)

        sc = ScrollView(size_hint=(1, 1))
        self.log_box = TextInput(text="", readonly=True, font_size="12sp", size_hint_y=None, height="450dp")
        style_box(self.log_box, (0.4, 0.4, 0.45, 0.9))
        sc.add_widget(self.log_box)
        root.add_widget(sc)
        return root

    def check_only(self, _):
        addr = self.addr_in.text.strip()
        self.target_bal = query_balance(addr)
        self.log_box.text = f"Hedef Adres: {addr}\nGuncel Bakiye: {self.target_bal}\nNot: Adresten seed geriye hesaplanamaz; Seed Dene rastgele deneme uretir."
        self.status.text = f"Bakiye alindi | Deneme: {self.tries}"

    def _step(self, _):
        addr = self.addr_in.text.strip()
        if not addr:
            self.stop_hunt(None)
            self.log_box.text = "Once hedef adres yaz."
            return
        if not self.target_bal:
            self.target_bal = query_balance(addr)
        self.tries += 1
        phrase, btc_c, xrp_c = gen_candidate_seed()
        matched = addr in (btc_c, xrp_c)
        self.log_box.text = (
            f"Hedef: {addr}\n"
            f"Bakiye: {self.target_bal}\n"
            f"Deneme #{self.tries}\n"
            f"Denenen Seed: {phrase}\n"
            f"Turetilen BTC: {btc_c}\n"
            f"Turetilen XRP: {xrp_c}\n"
            f"Eslesme: {'EVET' if matched else 'Hayir (rastgele deneme)'}"
        )
        self.status.text = f"Deneniyor | Deneme: {self.tries}"
        if matched:
            self.stop_hunt(None)
            self.status.text = f"ESLESME BULUNDU! Deneme: {self.tries}"

    def start_hunt(self, _):
        self.target_bal = ""
        if self.ev is None:
            self._step(0)
            self.ev = Clock.schedule_interval(self._step, 1.0)

    def stop_hunt(self, _):
        if self.ev is not None:
            self.ev.cancel()
            self.ev = None
        self.status.text = f"Durduruldu | Deneme: {self.tries}"


if __name__ == "__main__":
    AddrSeedHunterApp().run()
