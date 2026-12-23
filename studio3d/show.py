"""Emoji puzzles in 3D: an alien host and a panda look for the odd emoji ('odd') or read emoji words ('guess')."""
import random, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core, quiz

TH = dict(bar='#7a3cff', hink='#ffffff', bg='#fdfbff', ok='#ff3d81', ink='#22104d', dim='#e6dcff')
H = 650  # card height: taller cards cover the alien's antennae
GRID = [(8, 5), (10, 6), (11, 6)]; ORD = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh']


def grid(L, cols, rows, pos, img, mark):
    S = 186; im = Image.new('RGBA', (cols * S, rows * S)); d = ImageDraw.Draw(im)
    for i in range(cols * rows):
        e = img(L['b'] if i == pos else L['a'], int(S * .84)); im.alpha_composite(e, (int((i % cols + .5) * S - e.width / 2), int((i // cols + .5) * S - e.height / 2)))
    if mark:
        x, y = (pos % cols + .5) * S, (pos // cols + .5) * S; d.ellipse((x - S * .56, y - S * .56, x + S * .56, y + S * .56), outline='#ff2255', width=20)
    return im


def odd(p, ep, img, rnd):
    A, B = 20, 5; P = rnd.sample(['tekno', 'studyo', 'gece', 'ay'], 1)[0]; n = len(p['levels'])
    for i, L in enumerate(p['levels']):
        c, r = GRID[min(i, 2)]; pos = L['pos'] % (c * r); G = {m: grid(L, c, r, pos, img, m) for m in (False, True)}
        C = {s: ep.pic(core.card(f"LEVEL {i + 1}: {L['name']}", G[s == 'ok'], (), None, s, TH, H)) for s in (None, 5, 4, 3, 2, 1, 'ok')}
        if i == 0: ep.say(P, A, B, rnd.choice(['One of these emojis is different. Find it!', 'One emoji does not belong here. Can you see it?', 'Only sharp eyes finish level three.']), [C[None]], i)
        ep.say(P, A, B, ('' if i == 0 else rnd.choice(['Next level! ', 'Harder now! ', 'Good eyes! '])) + 'Five. Four. Three. Two. One!', [C[s] for s in ((5, 4, 3, 2, 1) if i == 0 else (None, 5, 4, 3, 2, 1))], i)
        ep.say(P, B, A, rnd.choice(['There it is! The {r} row!', 'Found it! In the {r} row!', 'Ha! It was hiding in the {r} row!']).format(r=ORD[pos // c]), [C['ok']], i)
    ep.say(P, A, B, 'How many did you find? Zero, one, two or three?')


def words(p, ep, img, rnd):
    A, B = 20, 5; P = 'tekno'; n = len(p['items']); R = ['Oh! {a}!', 'It has to be {a}!', 'Got it! {a}!', '{a}! That was tricky!', 'I see it now. {a}!']; rnd.shuffle(R)
    for i, (em, a) in enumerate(p['items']):
        L = [img(ch, 420) for ch in em if ch != '️']; w = sum(e.width for e in L) + 60 * (len(L) - 1); im = Image.new('RGBA', (w, 440)); x = 0
        for e in L: im.alpha_composite(e, (x, (440 - e.height) // 2)); x += e.width + 60
        C = {s: ep.pic(core.card(f'PUZZLE {i + 1} OF {n}', im, [a if s == 'ok' else '? ? ?'], a, s, TH, H)) for s in (None, 3, 2, 1, 'ok')}
        if i == 0: ep.say(P, A, B, f"Read the emojis. Guess the {p['cat'].lower()}!", [C[None]], i)
        ep.say(P, A, B, ('' if i == 0 else rnd.choice(['Next one. ', 'Try this. ', 'What about this? '])) + 'Three. Two. One!', [C[s] for s in (None, 3, 2, 1)], i)
        ep.say(P, B, A, R[i % len(R)].format(a='the ' + a if a in ('USA', 'UK', 'NETHERLANDS') else a.title()), [C['ok']], i)
    ep.say(P, A, B, 'How many did you get? Comment your score!')


def render(p, mp4, img, n=0):
    if p['kurgu'] not in ('odd', 'guess') or not core.on(n): return None
    rnd = random.Random(p['seed']); ep = core.Ep(Path(mp4).with_suffix(''), 'en', 'dans')
    (odd if p['kurgu'] == 'odd' else words)(p, ep, img, rnd); return core.make(ep, mp4)
