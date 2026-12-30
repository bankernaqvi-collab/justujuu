#!/usr/bin/env python3
"""Labelled diagrams for MDCAT units, drawn by Justujuu (audit of 29 Dec 2026, item 8) -> source/assets/img/mdcat/fig-*.svg.
Used in source/data/mdcat/extra/units.txt with a line  f|file.svg|caption. 640 wide, letters 20 or more, so they read on a phone."""
import math, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'img', 'mdcat')
N, R, T, G = '#1d2b4f', '#c0392b', '#0f766e', '#6b7280'
def tx(x, y, s, sz=20, c=N, a='middle', b=0): return f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{sz}" text-anchor="{a}" fill="{c}"{" font-weight=\"700\"" if b else ""}>{s}</text>'
def ln(x1, y1, x2, y2, c=N, w=3, ar=0, d=''): return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="{w}" fill="none"{" marker-end=\"url(#a)\"" if ar else ""}{f" stroke-dasharray=\"{d}\"" if d else ""}/>'
def box(x, y, w, h, s, f='#e3eefb', sz=20): 
    L = s.split('|'); return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{f}" stroke="{N}" stroke-width="2"/>' + ''.join(tx(x + w / 2, y + h / 2 + 7 + (i - (len(L) - 1) / 2) * (sz + 4), t, sz, b=i == 0) for i, t in enumerate(L))
def curve(P, c, w=4): return '<path d="M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in P) + f'" stroke="{c}" stroke-width="{w}" fill="none"/>'
def save(name, title, h, *parts):
    open(os.path.join(OUT, f'fig-{name}.svg'), 'w', encoding='utf-8').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 {h}" width="640" height="{h}" role="img"><title>{title}</title><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{N}"/></marker></defs><rect width="640" height="{h}" fill="#fff"/>' + ''.join(parts) + '</svg>')
axes = lambda xl, yl, h=430: ln(80, h - 60, 600, h - 60, ar=1) + ln(80, h - 60, 80, 30, ar=1) + tx(560, h - 22, xl, 21, b=1) + tx(94, 42, yl, 21, a='start', b=1)
# P-V: V from 1 to 4 (x = 100 + 120 V), P in units (y = 370 - 75 P); isothermal PV = 4, adiabatic PV^1.4 = 4
X = lambda v: 60 + 125 * v; Y = lambda p: 370 - 75 * p; V = [1 + i * .05 for i in range(61)]
save('pv', 'P-V graph of an isothermal and an adiabatic expansion', 430, axes('Volume V', 'Pressure P'), curve([(X(v), Y(4 / v)) for v in V], T), curve([(X(v), Y(4 / v ** 1.4)) for v in V], R),
     f'<circle cx="{X(1)}" cy="{Y(4)}" r="7" fill="{N}"/>', tx(204, 66, 'same start', 20, a='start'), tx(460, 168, 'Isothermal: T constant', 21, T, b=1, a='middle'), tx(460, 193, 'PV = constant, ΔU = 0', 20, T), tx(250, 340, 'Adiabatic: Q = 0', 21, R, b=1), tx(250, 363, 'steeper, the gas cools', 19, R))
# photoelectric: KEmax = hf - W
save('photoelectric', 'Largest kinetic energy of photoelectrons against frequency', 450, axes('Frequency f', 'Largest K.E.', 390), ln(230, 330, 560, 90, R, 4), ln(80, 439, 230, 330, R, 3, d='8 7'), f'<circle cx="230" cy="330" r="7" fill="{N}"/>', ln(200, 278, 226, 320, ar=1), tx(100, 245, 'threshold', 20, a='start'), tx(100, 268, 'frequency f₀', 20, a='start'), tx(420, 158, 'slope = h', 22, R, 'end', 1), tx(100, 440, '−W (work function)', 20, a='start'), tx(620, 440, 'brighter light: same line', 19, G, 'end'))
# hydrogen levels
E = [(1, 400), (2, 250), (3, 180), (4, 145), (5, 122)]; ev = {1: '−13.6 eV', 2: '−3.40 eV', 3: '−1.51 eV', 4: '−0.85 eV', 5: '−0.54 eV'}
P = [ln(90, y, 520, y, w=3) + tx(60, y + 7, f'n = {n}', 19) + tx(530, y + 6, ev[n], 18, a='start') for n, y in E] + [ln(90, 95, 520, 95, G, 2, d='7 6') + tx(60, 100, 'n = ∞', 18, G) + tx(530, 101, '0 (free)', 18, G, 'start')]
for i, y in enumerate([250, 180, 145]): P.append(ln(120 + 34 * i, y, 120 + 34 * i, 396, '#7c3aed', 3, 1))
for i, y in enumerate([180, 145, 122]): P.append(ln(265 + 34 * i, y, 265 + 34 * i, 246, R, 3, 1))
for i, y in enumerate([145, 122]): P.append(ln(425 + 34 * i, y, 425 + 34 * i, 176, T, 3, 1))
save('hydrogen', 'Energy levels of hydrogen and its series of lines', 450, tx(320, 40, 'Lines appear when the electron falls', 22, b=1), *P, tx(155, 433, 'Lyman: ultraviolet', 20, '#7c3aed', b=1), tx(330, 282, 'Balmer: visible', 20, R, b=1), tx(470, 213, 'Paschen: infrared', 19, T, b=1))
# mole map
save('moles', 'How to change mass, particles, gas volume and concentration into moles', 460, box(230, 190, 180, 80, 'MOLES (n)', '#fff3c4', 24), box(20, 30, 200, 70, 'Mass|in grams'), box(420, 30, 200, 70, 'Particles'), box(20, 360, 200, 70, 'Gas volume|at STP, dm³'), box(420, 360, 200, 70, 'Solution|mol/dm³'),
     ln(170, 104, 262, 186, ar=1), ln(470, 104, 378, 186, ar=1), ln(170, 356, 262, 274, ar=1), ln(470, 356, 378, 274, ar=1), tx(108, 150, '÷ molar mass', 21, R, b=1), tx(528, 150, '÷ 6.02 × 10²³', 21, R, b=1), tx(108, 325, '÷ 22.4', 21, R, b=1), tx(528, 325, '× volume (dm³)', 21, R, b=1), tx(320, 390, 'To go back,', 19, G), tx(320, 414, 'do the opposite', 19, G))
# unit cells
def cell(ox, name, extra, n):
    s = 120; d = 40; y = 95; A = [(ox, y + d), (ox + s, y + d), (ox + s, y + d + s), (ox, y + d + s)]; B = [(a + d, b - d) for a, b in A]; o = ''
    for Q in (A, B): o += ''.join(ln(*Q[i], *Q[(i + 1) % 4], G, 2) for i in range(4))
    o += ''.join(ln(*a, *b, G, 2) for a, b in zip(A, B)); o += ''.join(f'<circle cx="{a}" cy="{b}" r="10" fill="{T}"/>' for a, b in A + B)
    M = (ox + 80, y + 80)
    if extra == 'b': o += f'<circle cx="{M[0]}" cy="{M[1]}" r="13" fill="{R}"/>'
    if extra == 'f':
        for q in ((ox + 60, y + d + 60), (ox + 100, y + 60), (ox + 80, y + 20), (ox + 80, y + 140), (ox + 20, y + 80), (ox + 140, y + 80)): o += f'<circle cx="{q[0]}" cy="{q[1]}" r="9" fill="{R}"/>'
    return o + tx(ox + 80, 50, name, 20, b=1) + tx(ox + 80, 300, n[0], 18) + tx(ox + 80, 326, n[1], 21, R, b=1)
save('cells', 'Atoms that belong to one cubic unit cell', 380, cell(25, 'Simple', '', ('8 × ⅛', '1 atom')), cell(240, 'Body centred', 'b', ('8 × ⅛ + 1', '2 atoms')), cell(455, 'Face centred', 'f', ('8 × ⅛ + 6 × ½', '4 atoms')), tx(320, 364, 'A corner atom is shared by 8 cells, a face atom by 2', 19, G))
# periodic trends
save('trends', 'Trends in the periodic table', 430, f'<rect x="150" y="110" width="400" height="230" rx="10" fill="#e3eefb" stroke="{N}" stroke-width="2"/>', tx(350, 215, 'Periodic table', 26, b=1), tx(350, 248, '(s- and p-block)', 20), ln(150, 88, 550, 88, R, 4, 1), tx(350, 34, 'rise: ionization energy,', 21, R, b=1), tx(350, 62, 'electronegativity, acidic oxides', 21, R, b=1), ln(125, 110, 125, 340, T, 4, 1),
     tx(70, 170, 'atomic', 20, T, b=1), tx(70, 194, 'radius', 20, T, b=1), tx(70, 218, 'and', 20, T, b=1), tx(70, 242, 'metallic', 20, T, b=1), tx(70, 266, 'nature', 20, T, b=1), tx(70, 290, 'rise', 20, T, b=1), tx(350, 380, 'Across a period: more protons, same shell, so atoms shrink', 20), tx(350, 408, 'Down a group: more shells, so atoms grow', 20))
# d splitting
def lev(x, y, n, c=N): return ''.join(ln(x + 52 * i, y, x + 52 * i + 40, y, c, 5) for i in range(n))
save('dsplit', 'Splitting of d orbitals in an octahedral complex', 400, lev(25, 210, 5), tx(150, 250, 'free ion:', 20, b=1), tx(150, 275, 'five equal d orbitals', 19), lev(440, 110, 2, R), lev(415, 280, 3, T), ln(290, 206, 425, 116, G, 2, d='7 6'), ln(290, 214, 400, 278, G, 2, d='7 6'), tx(490, 84, 'e_g (two)'.replace('e_g', 'e<tspan baseline-shift="sub" font-size="15">g</tspan>'), 21, R, b=1), tx(490, 318, 't<tspan baseline-shift="sub" font-size="15">2g</tspan> (three)', 21, T, b=1), ln(590, 274, 590, 118, N, 3, 1), tx(580, 204, 'light taken in', 19, a='end'), tx(320, 366, 'The colour we see is the light that is left', 21, b=1))
# alcohols
save('alcohols', 'What acidified dichromate does to the three kinds of alcohol', 410, tx(320, 34, 'Warm with acidified K₂Cr₂O₇ (orange)', 22, b=1), box(15, 60, 180, 76, 'Primary|RCH₂OH'), box(240, 60, 170, 76, 'Aldehyde|RCHO', '#e9f5e4'), box(455, 60, 170, 76, 'Acid|RCOOH', '#fde8e4'), ln(197, 98, 236, 98, ar=1), ln(412, 98, 451, 98, ar=1), box(15, 175, 180, 76, 'Secondary|R₂CHOH'), box(240, 175, 170, 76, 'Ketone|R₂C=O', '#e9f5e4'), ln(197, 213, 236, 213, ar=1), tx(540, 208, 'stops here', 20, G), tx(540, 232, 'turns green', 20, T),
     box(15, 290, 180, 76, 'Tertiary|R₃COH'), tx(255, 322, 'no reaction, stays orange:', 20, a='start'), tx(255, 348, 'no H on the C that holds –OH', 20, a='start'))
# three kinds of selection
def bell(cx, base, h, s, c, d=''):
    P = [(cx + x, base - h * math.exp(-(x / s) ** 2 / 2)) for x in range(-85, 86, 5)]
    return f'<path d="M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in P) + f'" stroke="{c}" stroke-width="4" fill="none"' + (f' stroke-dasharray="{d}"' if d else '') + '/>'
two = curve([(530 + x, 270 - 125 * (math.exp(-((x + 45) / 17) ** 2 / 2) + math.exp(-((x - 45) / 17) ** 2 / 2))) for x in range(-85, 86, 5)], R)
save('selection', 'Directional, stabilising and disruptive selection', 400, *[ln(x - 90, 270, x + 90, 270, w=2) + tx(x, 298, 'feature →', 18, G) for x in (110, 320, 530)], bell(110, 270, 125, 28, G, '7 6'), curve([(110 + x, 270 - 125 * math.exp(-((x - 35) / 22) ** 2 / 2)) for x in range(-85, 86, 5)], R),
     bell(320, 270, 110, 34, G, '7 6'), bell(320, 270, 165, 15, R), bell(530, 270, 125, 28, G, '7 6'), two, tx(110, 44, 'Directional', 21, b=1), tx(320, 44, 'Stabilising', 21, b=1), tx(530, 44, 'Disruptive', 21, b=1), tx(110, 70, 'one end wins', 19), tx(320, 70, 'the middle wins', 19), tx(530, 70, 'both ends win', 19),
     ln(150, 345, 200, 345, G, 4, d='7 6'), tx(210, 351, 'before', 20, a='start'), ln(360, 345, 410, 345, R, 4), tx(420, 351, 'after', 20, a='start'))
# titration of 25 cm3 of 0.1 M acid with 0.1 M NaOH; pH computed
def ph(v, ka=None):
    lo, hi = 0.0, 14.0; c = 0.1 * 25 / (25 + v); na = 0.1 * v / (25 + v)
    for _ in range(60):
        m = (lo + hi) / 2; h = 10 ** -m; f = h + na - 1e-14 / h - (c if ka is None else c * ka / (ka + h))
        if f > 0: lo = m
        else: hi = m
    return m
XT = lambda v: 80 + v * 10; YT = lambda p: 390 - p * 24
VT = [i * .1 for i in range(0, 481)]
save('titration', 'pH during a titration with a strong base', 470, ln(80, 390, 600, 390, ar=1) + ln(80, 390, 80, 30, ar=1) + tx(470, 445, 'cm³ of NaOH added', 21, b=1) + tx(94, 42, 'pH', 21, a='start', b=1), ln(330, 390, 330, 60, G, 2, d='7 6'), ln(80, YT(7), 590, YT(7), G, 2, d='7 6'), tx(60, YT(7) + 7, '7', 20), tx(60, YT(1) + 7, '1', 20), tx(56, YT(13) + 7, '13', 20), tx(330, 416, '25', 20),
     curve([(XT(v), YT(ph(v))) for v in VT], T), curve([(XT(v), YT(ph(v, 1.8e-5))) for v in VT], R), tx(200, 325, 'strong acid (HCl)', 20, T, b=1), tx(190, 185, 'weak acid', 20, R, b=1), tx(190, 209, '(ethanoic)', 20, R), tx(345, 215, 'HCl: turns at pH 7', 20, T, a='start'), tx(345, 160, 'weak: at about 8.7', 20, R, a='start'))
# impedance triangle
save('impedance', 'Impedance triangle of a series RLC circuit', 390, f'<path d="M90 300L450 300L450 90Z" fill="#e3eefb" stroke="none"/>', ln(90, 300, 450, 300, T, 6), ln(450, 300, 450, 90, R, 6), ln(90, 300, 450, 90, N, 6), tx(270, 334, 'R', 26, T, b=1), tx(465, 195, 'X<tspan font-size="17" dy="6">L</tspan><tspan dy="-6"> − X</tspan><tspan font-size="17" dy="6">C</tspan>', 26, R, 'start', 1), tx(250, 172, 'Z', 28, N, b=1), tx(150, 290, 'φ', 24), tx(320, 40, 'Z² = R² + (X' + '<tspan font-size="16" dy="5">L</tspan><tspan dy="-5"> − X</tspan><tspan font-size="16" dy="5">C</tspan><tspan dy="-5">)²</tspan>', 25, b=1), tx(320, 374, 'cos φ = R ÷ Z  (power factor)', 22))
# forces on an incline of 30 degrees
c, s = math.cos(math.radians(30)), math.sin(math.radians(30)); bx, by = 340, 330 - 240 * s / c
q = [(-45, 0), (45, 0), (45, -56), (-45, -56)]; bl = [(bx + x * c + y * s * 1, by - x * s + y * c) for x, y in q]; mx, my = bx - 28 * s, by - 28 * c
save('incline', 'Forces on a block on a slope', 470, f'<path d="M100 330L520 330L520 {330 - 420 * s / c:.0f}Z" fill="#e9f5e4" stroke="{N}" stroke-width="3"/>', '<path d="M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in bl) + f'Z" fill="#fff3c4" stroke="{N}" stroke-width="3"/>', ln(mx, my, mx, my + 115, R, 4, 1), tx(mx + 14, my + 108, 'W = mg', 22, R, 'start', 1), ln(mx, my, mx - 100 * s, my - 100 * c, T, 4, 1), tx(mx - 58, my - 92, 'N = mg cos θ', 21, T, 'end', 1), ln(mx, my, mx + 110 * c, my - 110 * s, N, 4, 1), tx(mx + 80, my - 78, 'friction', 21, N, 'end', 1),
     ln(mx, my, mx - 100 * c, my + 100 * s, '#7c3aed', 4, 1), tx(mx - 95, my + 28, 'mg sin θ', 21, '#7c3aed', 'end', 1), tx(168, 322, 'θ', 24), tx(320, 420, 'Smooth slope: a = g sin θ', 22, b=1), tx(320, 450, 'Just starts to slide: tan θ = μ', 21))
print('figures drawn')
