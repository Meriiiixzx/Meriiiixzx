import os, json, random, urllib.request

USER = os.environ.get("GH_USER", "Meriiiixzx")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
LV = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
COL = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]  # GitHub contribution greens


def get_data():
    """returns (total_contributions, weeks) where weeks = list of 7-level lists"""
    if os.environ.get("TOTAL"):  # offline test mode
        r = random.Random(7)
        weeks = [[r.choices(range(5), [35, 20, 20, 15, 10])[0] for _ in range(7)] for _ in range(52)]
        return int(os.environ["TOTAL"]), weeks
    q = {"query": 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionLevel}}}}}}',
         "variables": {"u": USER}}
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps(q).encode(),
                                 headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[LV[d["contributionLevel"]] for d in w["contributionDays"]] for w in cal["weeks"]][-52:]
    return cal["totalContributions"], weeks


total, weeks = get_data()
flat = [l for w in weeks for l in w]
stages = [(100, "BABY SHARK"), (300, "YOUNG SHARK"), (700, "HUNTER SHARK"), (1500, "MEGA SHARK"), (10**9, "MEGALODON")]
stage = next(n for lim, n in stages if total < lim)
s = round(0.55 + 0.95 * min(total / 1500, 1), 2)      # shark size
CX = round(24 + 124 * s + 60)                          # shark home x
CY = 135
MX, MY = CX + 74 * s, CY + 12 * s                      # where the mouth is

# ---------- GitHub contribution floor (real data) ----------
FLOOR_Y = 246
floor, glowtiles = "", ""
for i, w in enumerate(weeks):
    for r, lv in enumerate(w):
        x, y = 24 + i * 14.46, FLOOR_Y + r * 5.8
        extra = ""
        if lv >= 3 and (i * 7 + r) % 5 == 0:
            extra = f'<animate attributeName="opacity" values="1;.55;1" dur="{2 + (i + r) % 3}s" repeatCount="indefinite"/>'
        floor += f'<rect x="{x:.1f}" y="{y:.1f}" width="11.6" height="4.4" rx="1" fill="{COL[lv]}">{extra}</rect>'
        if lv == 4:
            glowtiles += f'<rect x="{x:.1f}" y="{y:.1f}" width="11.6" height="4.4" fill="#39d353"/>'

# ---------- decorations ----------
def weed(x, h, c, dur):
    b = FLOOR_Y + 2
    return (f'<path d="M{x} {b} C{x-14} {b-h*.35} {x+14} {b-h*.7} {x} {b-h}" stroke="{c}" stroke-width="5" stroke-linecap="round" fill="none">'
            f'<animateTransform attributeName="transform" type="rotate" values="-4 {x} {b};4 {x} {b};-4 {x} {b}" dur="{dur}s" repeatCount="indefinite"/></path>')

weeds = "".join([weed(40, 62, "#0e4429", 4), weed(52, 84, "#26a641", 5), weed(64, 52, "#39d353", 3.6),
                 weed(735, 78, "#26a641", 4.2), weed(748, 56, "#39d353", 3.5), weed(760, 70, "#0e4429", 4.6)])

rocks = ('<path d="M300 250 C304 232 330 222 350 232 C366 240 370 246 374 250Z" fill="url(#rockG)"/>'
         '<path d="M560 250 C566 236 588 228 606 236 C620 242 624 247 628 250Z" fill="url(#rockG)"/>')

rays = "".join(
    f'<polygon points="{x},30 {x+w},30 {x+w-110},{FLOOR_Y} {x-150},{FLOOR_Y}" fill="url(#rayG)" opacity="{op}">'
    f'<animate attributeName="opacity" values="{op};{op*.35:.2f};{op}" dur="{d}s" repeatCount="indefinite"/>'
    f'<animateTransform attributeName="transform" type="translate" values="0 0;30 0;0 0" dur="{d+3}s" repeatCount="indefinite"/></polygon>'
    for x, w, d, op in [(110, 50, 6, .45), (300, 70, 8, .35), (470, 46, 7, .45), (640, 64, 9, .3)])

# git branch graph on the back wall
branches = '''<g opacity=".4" fill="none" stroke-width="2" stroke-linecap="round">
  <path d="M40 62 H760" stroke="#388bfd"/>
  <path d="M200 62 C230 62 230 100 260 100 H430 C460 100 460 62 490 62" stroke="#a371f7"/>
  <path d="M560 62 C590 62 590 120 620 120 H700" stroke="#39d353"/></g>'''
for (x, y, c) in [(120, 62, "#388bfd"), (200, 62, "#388bfd"), (260, 100, "#a371f7"), (340, 100, "#a371f7"), (430, 100, "#a371f7"),
                  (490, 62, "#a371f7"), (620, 62, "#388bfd"), (620, 120, "#39d353"), (700, 120, "#39d353")]:
    branches += (f'<circle cx="{x}" cy="{y}" r="4.5" fill="#0d1117" stroke="{c}" stroke-width="2" opacity=".55">'
                 f'<animate attributeName="opacity" values=".3;.8;.3" dur="{3 + x % 4}s" repeatCount="indefinite"/></circle>')

jelly = ('<g transform="translate(610 150)"><g><animateTransform attributeName="transform" type="translate" values="0 0;0 -18;0 0" dur="7s" repeatCount="indefinite"/>'
         '<g filter="url(#soft)" opacity=".9"><g><animateTransform attributeName="transform" type="scale" values="1 1;1.12 .88;1 1" dur="2.4s" repeatCount="indefinite"/>'
         '<path d="M-16 0 C-16 -24 16 -24 16 0 Q8 5 0 2 Q-8 5 -16 0Z" fill="url(#jellyG)"/></g>'
         '<g stroke="#d2b3ff" stroke-width="1.6" fill="none" stroke-linecap="round"><animateTransform attributeName="transform" type="skewX" values="-6;6;-6" dur="2.4s" repeatCount="indefinite"/>'
         '<path d="M-9 4 q-4 10 0 20 t0 20"/><path d="M-3 5 q-4 10 0 20 t0 24"/><path d="M4 5 q4 10 0 20 t0 22"/><path d="M10 4 q4 10 0 20 t0 18"/></g></g>'
         '<circle cx="0" cy="-8" r="26" fill="#a371f7" opacity=".25" filter="url(#glow)"/></g></g>')

bubbles = ""
for i in range(11):
    bx, r, dur = 722 + (i % 3) * 5, 2 + (i % 4) * .8, 5 + i * .45
    bubbles += (f'<circle cx="{bx}" cy="{FLOOR_Y}" r="{r}" fill="url(#bubG)" stroke="#d9faff" stroke-opacity=".7" stroke-width=".8">'
                f'<animate attributeName="cy" values="{FLOOR_Y};34" dur="{dur}s" begin="-{i*.8}s" repeatCount="indefinite"/>'
                f'<animate attributeName="cx" values="{bx};{bx+9};{bx-6};{bx+6}" dur="{dur}s" begin="-{i*.8}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="0;.95;.95;0" dur="{dur}s" begin="-{i*.8}s" repeatCount="indefinite"/></circle>')

# ---------- food: contributions flying into the shark's mouth ----------
active = [l for l in flat[-70:] if l > 0] or [1]
while len(active) < 12:
    active += active
food = ""
def feed(inner, y0, dur, begin):
    return (f'<g><animateTransform attributeName="transform" type="translate" values="840 {y0};{MX:.0f} {MY:.0f}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -5;0 0" dur="1.5s" repeatCount="indefinite"/>'
            f'<g><animateTransform attributeName="transform" type="scale" values="1;1;.15" keyTimes="0;.9;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;1;0" keyTimes="0;.9;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>{inner}</g></g></g>')
for k in range(12):
    lv = active[k % len(active)]
    sq = (f'<rect x="-8" y="-8" width="16" height="16" rx="3" fill="{COL[lv]}" opacity=".45" filter="url(#soft)"/>' if lv >= 3 else "") \
         + f'<rect x="-5.5" y="-5.5" width="11" height="11" rx="2" fill="{COL[lv]}" stroke="#fff" stroke-opacity=".25"/>'
    food += feed(sq, 55 + (k * 37) % 165, 6 + (k % 4) * .8, -(k * .6))
for k, (label, c) in enumerate([("commit", "#39d353"), ("PR", "#a371f7"), ("merge", "#a371f7"), ("star", "#e3b341"), ("fork", "#58a6ff")]):
    w = 14 + len(label) * 5.4
    pill = (f'<rect x="{-w/2}" y="-8" width="{w}" height="16" rx="8" fill="#0d1117" stroke="{c}" stroke-width="1.4"/>'
            f'<text y="3.4" text-anchor="middle" font-family="Verdana,Arial,sans-serif" font-size="9" font-weight="bold" fill="{c}">{label}</text>')
    food += feed(pill, 75 + (k * 53) % 140, 9, -(k * 1.9))

# ---------- the legendary shark (local coords, origin = center, faces right) ----------
cells = ""
for i, lv in enumerate(flat[-24:]):
    col, row = i // 3, i % 3
    fill, op = (COL[lv], 1) if lv else ("#16363f", .6)
    tw = f'<animate attributeName="opacity" values="1;.4;1" dur="{2 + i % 3}s" repeatCount="indefinite"/>' if lv >= 3 and i % 2 == 0 else ""
    cells += f'<rect x="{col*7}" y="{row*7}" width="5" height="5" rx="1" fill="{fill}" opacity="{op}">{tw}</rect>'

teeth = ""
for t in (.14, .28, .42, .56, .70, .84):
    x = (1 - t) ** 2 * 74 + 2 * (1 - t) * t * 60 + t ** 2 * 40
    y = (1 - t) ** 2 * 10 + 2 * (1 - t) * t * 22 + t ** 2 * 14
    teeth += f'<path d="M{x-2:.1f} {y:.1f} l4 0 l-2 5.5Z" fill="#fff"/>'

gills = "".join(f'<path d="M{x} -12 q-5 12 0 24"/>' for x in (36, 30, 24, 18))
sparks = "".join(
    f'<path d="M{x} {y-5} L{x+1.3} {y-1.3} L{x+5} {y} L{x+1.3} {y+1.3} L{x} {y+5} L{x-1.3} {y+1.3} L{x-5} {y} L{x-1.3} {y-1.3}Z" fill="#c9ffd9">'
    f'<animate attributeName="opacity" values="0;1;0" dur="{d}s" begin="{b}s" repeatCount="indefinite"/></path>'
    for x, y, d, b in [(-40, 52, 2.6, 0), (30, 50, 3, -1), (-105, -20, 2.8, -.5), (90, -30, 3.2, -2), (-10, -60, 2.4, -1.5), (60, 30, 2.9, -.7)])

shark = f'''
<g transform="scale({s})">
  <ellipse cx="-10" cy="0" rx="140" ry="50" fill="#39d353" opacity=".16" filter="url(#glow)"><animate attributeName="opacity" values=".08;.24;.08" dur="3.4s" repeatCount="indefinite"/></ellipse>
  {sparks}
  <!-- lunate tail -->
  <g><animateTransform attributeName="transform" type="rotate" values="-9 -72 0;9 -72 0;-9 -72 0" dur="1.2s" repeatCount="indefinite"/>
    <path d="M-72 -5 C-86 -24 -102 -48 -124 -70 C-114 -46 -110 -26 -106 -4 C-110 -2 -110 2 -106 4 C-108 22 -110 36 -112 52 C-96 40 -84 24 -72 5Z" fill="url(#finG)"/>
    <path d="M-76 -6 C-90 -26 -104 -46 -122 -66" stroke="#39d353" stroke-width="2" fill="none" filter="url(#soft)"/>
    <path d="M-76 -6 C-90 -26 -104 -46 -122 -66" stroke="#b6ffcf" stroke-width="1" fill="none"/>
  </g>
  <!-- far pectoral fin -->
  <path d="M30 18 C28 36 8 52 -16 58 C-8 44 0 32 0 22Z" fill="#0c2535"/>
  <!-- body -->
  <path id="bodyP" d="M80 4 C66 -14 40 -28 6 -32 C-26 -36 -52 -22 -76 -6 L-76 5 C-56 14 -34 26 -6 30 C26 33 62 24 80 4Z" fill="url(#bodyG)"/>
  <g clip-path="url(#bodyClip)">
    <rect x="-90" y="-45" width="180" height="90" fill="url(#shadeG)"/>
    <ellipse cx="14" cy="-26" rx="44" ry="4.5" fill="#fff" opacity=".35" filter="url(#soft)"/>
    <path d="M-60 10 C-40 22 -10 28 30 30 C54 29 70 22 78 6" stroke="#7dffd0" stroke-width="3.5" fill="none" opacity=".5" filter="url(#soft)"/>
    <path d="M74 3 C50 -4 14 -7 -30 -3 L-72 0" stroke="#39d353" stroke-width="2.4" fill="none" opacity=".85" filter="url(#soft)"/>
    <path d="M74 3 C50 -4 14 -7 -30 -3 L-72 0" stroke="#c9ffd9" stroke-width=".9" fill="none"/>
    <g transform="translate(-50 -17)">{cells}</g>
  </g>
  <path d="M80 4 C66 -14 40 -28 6 -32 C-26 -36 -52 -22 -76 -6" stroke="#9dffc9" stroke-opacity=".6" stroke-width="1.6" fill="none" filter="url(#soft)"/>
  <!-- crown dorsal fin + spines -->
  <path d="M-4 -33 C6 -48 20 -58 40 -64 C36 -52 38 -40 40 -29Z" fill="url(#finG)"/>
  <path d="M-2 -35 C8 -48 22 -57 38 -62" stroke="#39d353" stroke-width="2" fill="none" filter="url(#soft)"/>
  <path d="M-2 -35 C8 -48 22 -57 38 -62" stroke="#c9ffd9" stroke-width=".9" fill="none"/>
  <g fill="#0c2535" stroke="#39d353" stroke-width="1"><path d="M-22 -34 L-27 -46 L-14 -34Z"/><path d="M-36 -29 L-42 -40 L-28 -31Z"/><path d="M-50 -22 L-57 -32 L-42 -25Z"/></g>
  <path d="M-34 21 L-56 36 L-46 19Z" fill="url(#finG)"/>
  <!-- near pectoral fin -->
  <g><animateTransform attributeName="transform" type="rotate" values="-4 26 16;6 26 16;-4 26 16" dur="2.2s" repeatCount="indefinite"/>
    <path d="M34 16 C30 38 4 56 -28 62 C-14 46 -6 32 -4 20Z" fill="url(#finG)"/>
    <path d="M32 20 C22 40 2 54 -22 59" stroke="#39d353" stroke-width="1.6" fill="none" filter="url(#soft)"/>
  </g>
  <!-- gills, eye, mouth -->
  <g stroke="#39d353" stroke-width="1.8" fill="none" stroke-linecap="round"><g filter="url(#soft)">{gills}</g>{gills}</g>
  <circle cx="52" cy="-8" r="10" fill="#39d353" opacity=".35" filter="url(#soft)"/>
  <circle cx="52" cy="-8" r="6.5" fill="#04121a"/>
  <circle cx="52" cy="-8" r="5.2" fill="url(#irisG)"/>
  <ellipse cx="52.5" cy="-8" rx="1.4" ry="4" fill="#021008"/>
  <circle cx="54" cy="-10" r="1.5" fill="#fff"/>
  <path d="M74 10 Q60 22 40 14" stroke="#020b10" stroke-width="2.2" fill="none" stroke-linecap="round"/>
  {teeth}
</g>'''

TXT = f'{stage}  |  {total} contributions fed  |  size x{s}'
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 340" width="800" height="340">
<defs>
  <clipPath id="tankClip"><rect x="24" y="22" width="752" height="264" rx="6"/></clipPath>
  <clipPath id="bodyClip"><use href="#bodyP"/></clipPath>
  <filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="6"/></filter>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2"/></filter>
  <linearGradient id="waterG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a7f9c"/><stop offset=".5" stop-color="#0b3f66"/><stop offset="1" stop-color="#050f22"/></linearGradient>
  <linearGradient id="rayG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bfffe0" stop-opacity=".5"/><stop offset="1" stop-color="#bfffe0" stop-opacity="0"/></linearGradient>
  <linearGradient id="topLightG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d8fff0" stop-opacity=".45"/><stop offset="1" stop-color="#d8fff0" stop-opacity="0"/></linearGradient>
  <linearGradient id="rockG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a5d70"/><stop offset="1" stop-color="#18222d"/></linearGradient>
  <radialGradient id="jellyG" cx=".5" cy=".3" r=".8"><stop offset="0" stop-color="#f1e6ff"/><stop offset="1" stop-color="#a371f7" stop-opacity=".6"/></radialGradient>
  <radialGradient id="bubG" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#9fe8ff" stop-opacity=".1"/></radialGradient>
  <radialGradient id="vigG" cx=".5" cy=".45" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>
  <linearGradient id="bodyG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#071a2b"/><stop offset=".38" stop-color="#17435c"/><stop offset=".56" stop-color="#5f9aa6"/><stop offset=".7" stop-color="#c8efe6"/><stop offset="1" stop-color="#fff"/></linearGradient>
  <linearGradient id="shadeG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset=".85" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#000" stop-opacity=".18"/></linearGradient>
  <linearGradient id="finG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1f6a80"/><stop offset="1" stop-color="#06131d"/></linearGradient>
  <radialGradient id="irisG" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#d9ffe3"/><stop offset=".5" stop-color="#39d353"/><stop offset="1" stop-color="#0a5a22"/></radialGradient>
  <linearGradient id="hoodG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3d4654"/><stop offset=".5" stop-color="#1c232d"/><stop offset="1" stop-color="#0c1016"/></linearGradient>
  <linearGradient id="ledG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#39d353"/><stop offset=".5" stop-color="#e8fff0"/><stop offset="1" stop-color="#39d353"/></linearGradient>
  <linearGradient id="frameG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4c5766"/><stop offset=".5" stop-color="#1a2029"/><stop offset="1" stop-color="#333c4a"/></linearGradient>
  <linearGradient id="plateG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b3340"/><stop offset="1" stop-color="#10141b"/></linearGradient>
  <linearGradient id="textG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#39d353"/><stop offset="1" stop-color="#b6ffe5"/></linearGradient>
</defs>

<rect width="800" height="340" rx="14" fill="#0d1117"/>

<g clip-path="url(#tankClip)">
  <rect x="24" y="22" width="752" height="264" fill="url(#waterG)"/>
  <rect x="24" y="30" width="752" height="90" fill="url(#topLightG)"/>
  {rays}
  {branches}
  {rocks}
  <!-- contribution-graph seafloor -->
  <rect x="24" y="{FLOOR_Y-2}" width="752" height="44" fill="#0b0f14"/>
  <g opacity=".5" filter="url(#soft)">{glowtiles}</g>
  {floor}
  {weeds}
  {jelly}

  <!-- shadow -->
  <ellipse cx="{CX}" cy="{FLOOR_Y-4}" rx="{round(70*s)}" ry="{round(6*s,1)}" fill="#000" opacity=".3" filter="url(#soft)">
    <animateTransform attributeName="transform" type="translate" values="-14 0;14 0;-14 0" keyTimes="0;.5;1" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" dur="9s" repeatCount="indefinite"/></ellipse>

  <!-- shark -->
  <g transform="translate({CX} {CY})">
    <g><animateTransform attributeName="transform" type="translate" values="-14 0;14 0;-14 0" keyTimes="0;.5;1" calcMode="spline" keySplines=".4 0 .6 1;.4 0 .6 1" dur="9s" repeatCount="indefinite"/>
      <g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="3.2s" repeatCount="indefinite"/>
        <g><animateTransform attributeName="transform" type="rotate" values="-2;2;-2" dur="4s" repeatCount="indefinite"/>
          {shark}
        </g>
      </g>
    </g>
  </g>

  {food}
  {bubbles}
  <ellipse cx="724" cy="{FLOOR_Y-2}" rx="9" ry="3.5" fill="#6b7a89"/>
  <rect x="24" y="22" width="752" height="264" fill="url(#vigG)"/>
  <polygon points="60,22 150,22 96,286 24,286" fill="#fff" opacity=".05"/>
  <polygon points="170,22 190,22 140,286 120,286" fill="#fff" opacity=".05"/>
</g>

<rect x="17" y="15" width="766" height="278" rx="14" fill="none" stroke="url(#frameG)" stroke-width="14"/>
<rect x="24" y="22" width="752" height="264" rx="6" fill="none" stroke="#bfffe0" stroke-opacity=".2" stroke-width="1.5"/>
<rect x="10" y="8" width="780" height="24" rx="10" fill="url(#hoodG)"/>
<text x="44" y="21" font-family="Consolas,Menlo,monospace" font-size="10" fill="#8b949e">~/{USER} $ git feed --shark</text>
<rect x="40" y="26" width="720" height="5" rx="2.5" fill="#39d353" opacity=".7" filter="url(#glow)"/>
<rect x="40" y="26" width="720" height="5" rx="2.5" fill="url(#ledG)"><animate attributeName="opacity" values=".85;1;.85" dur="3s" repeatCount="indefinite"/></rect>
<g fill="#aab7c6"><circle cx="22" cy="20" r="2.4"/><circle cx="778" cy="20" r="2.4"/><circle cx="22" cy="292" r="2.4"/><circle cx="778" cy="292" r="2.4"/></g>
<rect x="30" y="300" width="740" height="38" rx="9" fill="url(#plateG)"/>
<rect x="30" y="300" width="740" height="2" fill="#fff" opacity=".15"/>
<text x="400" y="324" text-anchor="middle" font-family="Verdana,Arial,sans-serif" font-size="15" font-weight="bold" letter-spacing="1.5" fill="#39d353" opacity=".6" filter="url(#soft)">{TXT}</text>
<text x="400" y="324" text-anchor="middle" font-family="Verdana,Arial,sans-serif" font-size="15" font-weight="bold" letter-spacing="1.5" fill="url(#textG)">{TXT}</text>
</svg>'''

open("shark.svg", "w", encoding="utf-8").write(svg)
print(stage, total, s, f"{len(svg)//1024} KB")
