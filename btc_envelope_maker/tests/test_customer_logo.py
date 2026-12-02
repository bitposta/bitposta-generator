"""Buyer (corporate) logo: the blank outside face of a sealed envelope, plus the guide.

A sealed Regency envelope shows the address QR on one outside face and, on the
other, the blank back of the folded top flap. The buyer's logo is printed on that
blank face (turned 180 degrees, because the flap folds over a horizontal crease)
and on the public guidance leaf. No logo configured means no change at all.
"""
import subprocess

from PIL import Image
import pytest

from test_generator_security import gen, deny_random_generation, cli
from test_generator_crypto import decode_qrs

DPI = 150


def make_logo(path):
    """A solid black block: unambiguous ink, no fonts, no external asset."""
    Image.new('RGB', (120, 40), 'black').save(path)
    return path


def page_image(pdf, page, tmp_path, dpi=DPI):
    out = tmp_path / f'page-{page}-{dpi}'
    subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(dpi),
                    '-singlefile', '-png', str(pdf), str(out)], check=True, capture_output=True)
    return Image.open(str(out) + '.png')


def ink(image, box, floor=240):
    """Non-white pixel count inside a box given in mm from the page's bottom-left."""
    k = DPI / 25.4
    x0, y0, x1, y1 = box
    height = image.size[1]
    crop = image.crop((int(x0 * k), int(height - y1 * k), int(x1 * k), int(height - y0 * k)))
    return sum(1 for pixel in crop.convert('L').tobytes() if pixel < floor)


def render(tmp_path, layout, logo, name, words=12):
    cfg = dict(gen.DEFAULTS, _logo=None, _customer_logo=logo, layout=layout)
    gen.register_fonts(cfg)
    wallets = [gen.Wallet(f'0587k4530{i}', gen.TEST_ADDRESS, gen.TEST_MNEMONIC)
               for i in range(4)]
    pdf = tmp_path / f'{name}.pdf'
    with gen.private_creation():
        assert gen.render_sheets(cfg, gen.make_plan(cfg), wallets, {'sheet': pdf}, False) == 1
    return pdf


# The card leaf: lowest leaf of the back page starts at the page origin, so leaf
# millimetres are page millimetres. The logo is centred on x=85.6 (leaf axis) and
# y=108 (inside the blank top-flap band 82..148, clear of the seal tab at 136).
CARD_LOGO_BOX = (77, 101, 133, 115)
# The full-A4 back page: the flap band is sheet y 189..297, logo centred at y=243.
A4_LOGO_BOX = (63, 231, 147, 255)
# Guide leaf, first card at (7, 153): the logo sits between serial and QRs.
GUIDE_LOGO_BOX = (25, 270, 85, 279)


def test_card_layout_prints_the_buyer_logo_on_the_blank_face_and_the_guide(tmp_path):
    logo = make_logo(tmp_path / 'buyer.png')
    plain = render(tmp_path, 'regency_card', None, 'plain')
    branded = render(tmp_path, 'regency_card', logo, 'branded')
    # page 2 = backs of the first pair; page 5 = the public guidance leaf
    for page, box in ((2, CARD_LOGO_BOX), (5, GUIDE_LOGO_BOX)):
        before = ink(page_image(plain, page, tmp_path), box)
        after = ink(page_image(branded, page, tmp_path), box)
        assert after > before + 2000, f'no buyer logo on page {page}: {before} -> {after}'
    assert ink(page_image(plain, 2, tmp_path), CARD_LOGO_BOX) < 50


def test_full_a4_regency_prints_the_buyer_logo_on_the_blank_flap_band(tmp_path):
    logo = make_logo(tmp_path / 'buyer.png')
    plain = render(tmp_path, 'regency', None, 'a4-plain')
    branded = render(tmp_path, 'regency', logo, 'a4-branded')
    before = ink(page_image(plain, 2, tmp_path), A4_LOGO_BOX)
    after = ink(page_image(branded, 2, tmp_path), A4_LOGO_BOX)
    assert before < 50
    assert after > before + 5000


def test_buyer_logo_never_covers_the_address_qr_or_the_secret_face(tmp_path):
    logo = make_logo(tmp_path / 'buyer.png')
    branded = render(tmp_path, 'regency_card', logo, 'branded')
    # the address QR on the back page and the recovery QR inside must both still decode
    assert set(decode_qrs(page_image(branded, 4, tmp_path, dpi=300))) == {gen.TEST_ADDRESS}
    assert set(decode_qrs(page_image(branded, 3, tmp_path, dpi=600))) == {gen.TEST_MNEMONIC}


def test_logo_placement_avoids_the_seal_tab_and_both_fold_creases():
    # the card logo stays inside the blank flap band, clear of the seal tab
    assert gen.CARD_TOP_FOLD < gen.CARD_BUYER_LOGO_CY < gen.CARD_LEAF_H - gen.CARD_SEAL_TAB
    assert gen.CARD_BUYER_LOGO_CY - gen.CARD_BUYER_LOGO_MAX_H / 2 > gen.CARD_TOP_FOLD
    assert gen.CARD_BUYER_LOGO_CY + gen.CARD_BUYER_LOGO_MAX_H / 2 < gen.CARD_LEAF_H - gen.CARD_SEAL_TAB
    assert gen.CARD_BUYER_LOGO_MAX_W < gen.CARD_ENV_W - 2 * gen.CARD_TEXT_INSET
    # the A4 logo stays inside the top-flap band, centred on the page axis
    assert 189 < gen.REGENCY_BUYER_LOGO_CY - gen.REGENCY_BUYER_LOGO_MAX_H / 2
    assert gen.REGENCY_BUYER_LOGO_CY + gen.REGENCY_BUYER_LOGO_MAX_H / 2 < 297
    assert gen.REGENCY_BUYER_LOGO_MAX_W < 105


def test_back_pages_request_the_logo_turned_upside_down_and_the_guide_upright(monkeypatch):
    from unittest.mock import Mock
    cfg = dict(gen.DEFAULTS, _logo=None, _customer_logo='buyer.png')
    rec = gen.Wallet('0587k45300', gen.TEST_ADDRESS, gen.TEST_MNEMONIC)
    calls = []
    monkeypatch.setattr(gen, 'draw_customer_logo',
                        lambda c, path, cx, cy, max_w, max_h, rotate=False:
                        calls.append((path, round(cx, 2), round(cy, 2), rotate)))
    gen.draw_regency_back(Mock(), cfg, rec, False)
    gen.draw_regency_card_back(Mock(), cfg, rec, 0, False)
    gen.draw_regency_accounts(Mock(), cfg, [rec] * 4, False)
    assert calls[0][0] == 'buyer.png' and calls[0][3] is True
    assert calls[1][3] is True
    assert all(call[3] is False for call in calls[2:]) and len(calls) == 6


def test_draw_customer_logo_without_a_path_draws_nothing():
    from unittest.mock import Mock
    canvas = Mock()
    gen.draw_customer_logo(canvas, None, 0, 0, 10 * gen.mm, 10 * gen.mm, rotate=True)
    assert not canvas.method_calls


def test_cli_customer_logo_overrides_config_and_a_missing_file_stops_the_run(cli, tmp_path):
    logo = make_logo(tmp_path / 'buyer.png')
    cli.run('--regency-card', '--preview', '--customer-logo', str(logo))
    assert cli.cfg['_customer_logo'] == logo
    with pytest.raises(SystemExit):
        cli.run('--preview', '--customer-logo', str(tmp_path / 'missing.png'))


def test_config_customer_logo_resolves_next_to_the_config_file(tmp_path, capsys):
    make_logo(tmp_path / 'buyer.png')
    config = tmp_path / 'config.toml'
    config.write_text('customer_logo = "buyer.png"\n', encoding='utf-8')
    assert gen.load_config(config)['_customer_logo'] == tmp_path / 'buyer.png'
    config.write_text('customer_logo = "gone.png"\n', encoding='utf-8')
    assert gen.load_config(config)['_customer_logo'] is None
    assert 'customer logo file not found' in capsys.readouterr().out


def test_without_a_customer_logo_the_blank_face_stays_blank(tmp_path):
    # The new feature must cost nothing when it is not used.
    cfg = dict(gen.DEFAULTS, _logo=None, layout='regency_card')
    gen.register_fonts(cfg)
    assert cfg.get('customer_logo') == '' and cfg.get('_customer_logo') is None
    wallets = [gen.Wallet(f'0587k4530{i}', gen.TEST_ADDRESS, gen.TEST_MNEMONIC) for i in range(4)]
    pdf = tmp_path / 'plain.pdf'
    with gen.private_creation():
        gen.render_sheets(cfg, gen.make_plan(cfg), wallets, {'sheet': pdf}, False)
    assert ink(page_image(pdf, 2, tmp_path), CARD_LOGO_BOX) < 50
