"""The printed Persian paragraph direction and the buyer-facing guide contract.

Two failures reached paper before this module existed:

1. python-bidi took the base direction from the FIRST STRONG character, so a
   line starting with a number or a Latin word was ordered left-to-right: the
   step number "۱)" jumped to the far left of the line and the "QR" of the
   security warning landed glued to the next sentence, reading as if QR belonged
   to it. A Persian sentence is an RTL paragraph whatever it starts with.
2. The reverse of the public accounts leaf once explained itself ("this sheet is
   the back of the envelope guide") instead of telling the buyer what to press.
   It must read as three plain steps matching the BlueWallet screens, name the
   support channel, and never carry a secret.
"""
import subprocess

from test_generator_security import gen


def test_a_persian_line_starting_with_latin_is_ordered_right_to_left():
    # "QR" is the first word, so in an RTL paragraph it must sit at the RIGHT
    # end of the shaped (visual, left-to-right) string.
    assert gen.shape('QR آدرس حساب برای دریافت بیت کوین است.').rstrip().endswith('QR')
    # A Persian number prefix stays at the start of the line, which is the RIGHT
    # edge: the last characters of the shaped string.
    shaped = gen.shape('۱. «اسکن» را بزنید: QR پشت پاکت برای دیدن واریزی‌ها.')
    assert shaped.endswith('۱') and shaped[-2] == '.', shaped[-12:]
    # A line with no Persian at all is left alone, byte for byte.
    assert gen.shape('https://bitposta.com/s/0587k45300') == 'https://bitposta.com/s/0587k45300'


def test_guide_is_three_plain_steps_with_the_support_channel():
    assert len(gen.ACCOUNTS_GUIDE_STEPS) == 3
    foot = ' '.join(gen.ACCOUNTS_GUIDE_FOOT)
    text = ' '.join([gen.ACCOUNTS_GUIDE_TITLE, *gen.ACCOUNTS_GUIDE_STEPS,
                     gen.ACCOUNTS_GUIDE_WARN, foot])
    for control in ('هم‌اکنون اضافه کن', 'واردکردن کیف پول', 'اسکن'):
        assert control in text, f'the guide must name the button the buyer taps: {control}'
    # The plain domain, not one social profile: the site, Telegram and Instagram
    # are all reachable from it. The mailbox is printed beside it.
    assert 'bitposta.ir' in foot
    assert 'instagram.com' not in foot
    assert gen.PRINTABLE_EMAIL in foot
    # No guillemets: they are mirrored by bidi and print as »…«.
    assert '«' not in text and '»' not in text
    # No bidi control characters either: the bundled Persian font has no glyph
    # for them, so reportlab printed them as empty boxes on the sheet.
    for control in ('\u200e', '\u200f', '\u2066', '\u2069', '\u202a', '\u202c'):
        assert control not in text, 'bidi controls print as missing-glyph boxes'
    # The buyer is told both what each QR does and what must never be shared.
    assert 'پشت پاکت' in text and 'داخل پاکت' in text
    assert 'هیچ‌کس' in gen.ACCOUNTS_GUIDE_WARN
    # No self-referential filler about which face the reader is holding.
    for meta in ('پشت راهنما', 'پشت برگ', 'این برگ، پشت'):
        assert meta not in text


def test_guide_icons_are_light_line_art_not_solid_blocks():
    """Bulk printing: the icons must not become ink-heavy filled shapes."""
    fills, strokes = [], []

    class FakeCanvas:
        def saveState(self): pass
        def restoreState(self): pass
        def setStrokeColor(self, *a): pass
        def setLineWidth(self, *a): pass
        def setFillColor(self, *a): pass
        def roundRect(self, x, y, w, h, r, stroke=0, fill=0):
            (fills if fill and not stroke else strokes).append((w, h))
        def line(self, *a): strokes.append(('line',))

    for step in (1, 2, 3):
        gen.draw_guide_icon(FakeCanvas(), 0, 0, step)
    assert strokes, 'each icon is drawn from thin lines'
    # Both sides are in points: the canvas this draws on is reportlab's. Three
    # icons share this budget, and each one gets a single thin pill, ~3% of its
    # own box; a filled screen or a solid phone body would blow straight past it.
    icon_area = (gen.GUIDE_ICON_W * gen.mm) * (gen.GUIDE_ICON_H * gen.mm)
    filled = sum(w * h for w, h in fills)
    assert filled < icon_area * 0.15, 'a filled area this large eats printer ink'


def test_the_rendered_guide_back_is_plain_text_and_secret_free(tmp_path):
    from test_qr_per_wallet_mapping import WALLETS, render

    pdf, _ = render(tmp_path, 'regency_card', 'guide-back')
    pages = subprocess.run(['pdftotext', '-raw', str(pdf), '-'], check=True,
                           capture_output=True, text=True).stdout.split('\f')
    back = pages[5]
    assert 'BlueWallet' in back and 'bitposta.ir' in back and gen.PRINTABLE_EMAIL in back
    secret_words = {w for wallet in WALLETS for w in wallet.mnemonic.split()}
    assert not secret_words & set(back.split()), 'the buyer guide must never print a secret'
