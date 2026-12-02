"""Every printed QR belongs to ITS OWN wallet, not just to the batch.

The older layout tests build the batch from one shared vector (TEST_ADDRESS /
TEST_MNEMONIC), so a slot mix-up -- leaf 1 printing leaf 2's address -- decodes to
the expected value and passes. This module renders four wallets with four DISTINCT
public vectors (the standard BIP39 test entropies, no runtime entropy) and checks,
per leaf and per card, that the decoded QR payload is exactly that wallet's.

A wrong address on a sealed envelope's back is the worst failure this tool can
ship: the customer would fund an address whose recovery words are not inside.
"""
import subprocess

from PIL import Image
import pytest

from test_generator_security import gen, deny_random_generation
from test_generator_crypto import decode_qrs

# Standard public BIP39 test entropies -> four distinct, reproducible wallets.
ENTROPIES = ('00000000000000000000000000000000', '7f7f7f7f7f7f7f7f7f7f7f7f7f7f7f7f',
             '80808080808080808080808080808080', 'ffffffffffffffffffffffffffffffff')


def _vectors():
    from bip_utils import Bip39MnemonicGenerator
    phrases = []
    for entropy in ENTROPIES:
        phrase = Bip39MnemonicGenerator().FromEntropy(bytes.fromhex(entropy))
        phrases.append(phrase.ToStr() if hasattr(phrase, 'ToStr') else str(phrase))
    return [(gen.derive_address(p), p) for p in phrases]


VECTORS = _vectors()
WALLETS = [gen.Wallet(f'0587k4530{i}', address, phrase)
           for i, (address, phrase) in enumerate(VECTORS)]


def render(tmp_path, layout, name):
    cfg = dict(gen.DEFAULTS, _logo=None, _customer_logo=None, layout=layout)
    gen.register_fonts(cfg)
    plan = gen.make_plan(cfg)
    pdf = tmp_path / f'{name}.pdf'
    with gen.private_creation():
        gen.render_sheets(cfg, plan, WALLETS, {'sheet': pdf}, False)
    return pdf, plan


def page(image_pdf, page, tmp_path, dpi):
    out = tmp_path / f'{image_pdf.stem}-{page}-{dpi}'
    subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(dpi),
                    '-singlefile', '-png', str(image_pdf), str(out)], check=True, capture_output=True)
    return Image.open(str(out) + '.png')


def crop_mm(image, x0, y0, x1, y1, page_mm=(210, 297)):
    """Box in millimetres measured from the page's bottom-left corner."""
    k = image.size[0] / page_mm[0]
    height = image.size[1]
    return image.crop((int(x0 * k), int(height - y1 * k), int(x1 * k), int(height - y0 * k)))


def one(image, where):
    decoded = decode_qrs(image)
    assert len(decoded) == 1, f'{where}: expected exactly one QR, decoded {decoded}'
    return decoded[0]


def test_card_layout_prints_each_wallets_own_address_and_words(tmp_path):
    pdf, _ = render(tmp_path, 'regency_card', 'card')
    # two leaves per page: translate y=0 (bottom) is the pair's FIRST wallet
    for own, other in ((0, 1), (1, 0)):
        inside = page(pdf, 1, tmp_path, 600)
        back = page(pdf, 2, tmp_path, 300)
        assert one(crop_mm(inside, 0, own * gen.CARD_LEAF_H, 210,
                           (own + 1) * gen.CARD_LEAF_H), f'inside leaf {own}') == WALLETS[own].mnemonic
        assert one(crop_mm(back, 0, own * gen.CARD_LEAF_H, 210,
                           (own + 1) * gen.CARD_LEAF_H), f'back leaf {own}') == WALLETS[own].address
        assert one(crop_mm(back, 0, other * gen.CARD_LEAF_H, 210,
                           (other + 1) * gen.CARD_LEAF_H), f'back leaf {other}') == WALLETS[other].address


def test_card_layout_guidance_leaf_pairs_each_address_with_its_serial(tmp_path):
    pdf, _ = render(tmp_path, 'regency_card', 'card-guide')
    guide = page(pdf, 5, tmp_path, 300)
    for i, wallet in enumerate(WALLETS):
        row, col = divmod(i, 2)
        x, y = 7 + col * 100, 153 - row * 146
        card = crop_mm(guide, x, y, x + 96, y + 137)
        decoded = set(decode_qrs(card))
        assert decoded == {wallet.address, 'https://bitposta.com/s/' + wallet.serial}, (i, decoded)


def test_full_a4_layout_prints_each_wallets_own_address_and_words(tmp_path):
    pdf, _ = render(tmp_path, 'regency', 'a4')
    # one envelope per page: page 2k+1 is the back of wallets[k], page 2k+2 its inside
    for i, wallet in enumerate(WALLETS[:2]):          # first and last slot of the first group
        assert one(page(pdf, 2 * i + 1, tmp_path, 400), f'A4 inside {i}') == wallet.mnemonic
        assert one(page(pdf, 2 * i + 2, tmp_path, 400), f'A4 back {i}') == wallet.address
    guide = page(pdf, 9, tmp_path, 300)
    for i, wallet in enumerate(WALLETS):
        row, col = divmod(i, 2)
        x, y = 7 + col * 100, 153 - row * 146
        decoded = set(decode_qrs(crop_mm(guide, x, y, x + 96, y + 137)))
        assert decoded == {wallet.address, 'https://bitposta.com/s/' + wallet.serial}, (i, decoded)


@pytest.mark.parametrize('layout', ['pairs', 'separate'])
def test_plain_card_layout_prints_address_and_explorer_qr_per_wallet(tmp_path, layout):
    cfg = dict(gen.DEFAULTS, _logo=None, layout=layout)
    gen.register_fonts(cfg)
    plan = gen.make_plan(cfg)
    wallets = WALLETS[:2]
    targets = {key: tmp_path / f'{layout}-{key}.pdf'
               for key in (['public', 'private'] if layout == 'separate' else ['sheet'])}
    with gen.private_creation():
        gen.render_sheets(cfg, plan, wallets, targets, False)
    public_key = 'public' if layout == 'separate' else 'sheet'
    private_key = 'private' if layout == 'separate' else 'sheet'
    public = page(targets[public_key], 1, tmp_path, 400)
    private = page(targets[private_key], 1, tmp_path, 400)
    explorer = cfg['explorer_url']
    for i, wallet in enumerate(wallets):
        for kind, x, y in plan.cards(i):
            image = public if kind == 'public' else private
            card = crop_mm(image, x, plan.page_h - y - plan.ch, x + plan.cw, plan.page_h - y)
            decoded = set(decode_qrs(card))
            if kind == 'public':
                # the explorer QR concatenates the configured URL and THIS address
                assert decoded == {wallet.address, explorer + wallet.address}, (i, decoded)
            else:
                assert decoded == {wallet.mnemonic}, (i, decoded)
