# Generates index.html once from images/manifest.json + the copy. Dev tool; the output is committed and served static.
import json, html, re, hashlib, math
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scenes import scene, thing, view, deep, picture_of, u, kid
root=str(pathlib.Path(__file__).resolve().parent.parent)   # was the cloud machine's /home/user/portfolio/di-site; it runs anywhere now
man=json.load(open(f'{root}/images/manifest.json'))
logo=open(f'{root}/assets/logo/inline-logo.html').read().strip()
navlogo=logo.replace(' role="img" aria-labelledby="logoTitle"><title id="logoTitle">Developmental Improvisation</title>', ' aria-hidden="true">')
assert navlogo!=logo
sprite=open(f'{root}/assets/icons.svg').read().strip()
whitemark=open(f'{root}/assets/logo/dilogo.svg').read()
whitemark_paths=''.join(re.findall(r'<path[^>]*/>',whitemark)).replace('fill="white"','fill="currentColor"')
# Each stylesheet and the script are stamped with a hash of their own bytes, not the date. CSS is served immutable
# for a year (the portfolio's vercel.json), and on 2026-10-13 eight rounds shipped under one date stamp: anybody who
# loaded the first kept its stylesheets through the next seven. A hash changes exactly when the file does.
def V(path): return hashlib.sha1(open(f'{root}/{path}','rb').read()).hexdigest()[:10]
# the one picture a stylesheet names (the ring round the main action, tools/ring.mjs) is stamped here too, before the stylesheet's own stamp is taken
import re as _re; _c=f'{root}/css/components.css'; _t=open(_c).read(); _n=_re.sub(r'assets/ring\.webp(\?v=\w+)?',"assets/ring.webp?v="+V('assets/ring.webp'),_t)
if _n!=_t: open(_c,'w').write(_n)

ALT={
 'bow-ties-wall':'Three performers in white shirts and bow ties strike a pose against a brick wall',
 'yellow-trousers':'A workshop participant in yellow trousers laughs mid-step on a foam-mat floor while the group watches',
 'bow-tie-chairs':'Two children in white shirts and bow ties sit on folding chairs in a scene while a third crouches towards them',
 'circle-hands':'Workshop participants reach their hands toward each other in a circle',
 'blue-shirts':'Three children in blue T-shirts dance on a black stage',
 'laugh-hat':'A participant in a bucket hat laughs with his eyes closed',
 'conga-line':'Six teenagers in white shirts and ties bend forward in a line across a stage',
 'linda-laughing':'Linda Kellogg Fulton laughs while leading a session',
 'boy-fist':'A boy in a blue shirt punches the air and laughs, another boy behind him',
 'kids-bw-small':'Four children in white shirts sit and stand together on a stage, in black and white',
 'cast-stage-small':'A cast of eight in white shirts and coloured ties takes a bow on a lit stage',
 'floor-game':'A participant in green crawls across the floor during a group game while others raise their hands',
 'three-teens':'Three teenagers in white shirts and ties play a scene on a grey set',
 'row-linked-arms':'Three participants stand in a row with their arms linked',
 'scene-handshake':'A boy in a plaid shirt and a bowler hat shakes hands with a girl in a scene',
 'linda-stage':'Linda Kellogg Fulton speaks on stage holding a foam prop',
 'three-men':'Three young men in white shirts and ties lean into a conversation, one with a hand on his chest',
 'linda-portrait':'Linda Kellogg Fulton, in black and white, holding one foot up beside her',
 'linda-circle':'Linda Kellogg Fulton leads five children standing in a circle with their arms out',
 'kids-dancing':'Children dance across a bright studio floor',
 'kids-running':'Children run and jump across a studio floor beside a Christmas tree',
 'cast-pose':'Ten children pose together on a stage set with their arms out',
 'two-lines':'Children in two facing lines reach their hands across to each other',
 'zoom-group':'A workshop group poses on a green floor under a screen showing Linda on a video call',
 'duo-brick':'Two adults in white shirts play a scene in front of a brick wall',
}
POS={'yellow-trousers':'50% 40%','bow-tie-chairs':'25% 50%','circle-hands':'45% 50%','blue-shirts':'40% 50%','laugh-hat':'50% 30%','conga-line':'68% 45%','linda-laughing':'50% 30%','bow-ties-wall':'40% 45%','floor-game':'40% 60%','three-teens':'50% 45%','row-linked-arms':'50% 50%','scene-handshake':'22% 45%','linda-stage':'50% 30%','three-men':'50% 40%',
     'linda-portrait':'22% 40%','boy-fist':'50% 40%','kids-bw-small':'50% 50%','cast-stage-small':'50% 50%','linda-circle':'45% 50%','kids-dancing':'50% 50%','kids-running':'50% 50%','cast-pose':'50% 55%','two-lines':'52% 55%','zoom-group':'50% 55%','duo-brick':'50% 45%'}

USED=[]
def picture(name, sizes, lazy=True, cls='', ratio=None, button=True, big=False, ghost=False):
    m=man[name]; srcs=[w for w in m['sizes'] if big or w<=960]
    av=', '.join(f'images/{name}-{w}.avif {w}w' for w in srcs); wp=', '.join(f'images/{name}-{w}.webp {w}w' for w in srcs)
    load='loading="lazy" ' if lazy else 'fetchpriority="high" '
    img=(f'<img src="images/{m["jpeg"]}" width="{m["width"]}" height="{m["height"]}" alt="{html.escape(ALT[name])}" '
         f'{load}decoding="async">')
    pic=f'<picture><source type="image/avif" srcset="{av}" sizes="{sizes}"><source type="image/webp" srcset="{wp}" sizes="{sizes}">{img}</picture>'
    if not button: return pic
    if ghost: return f'<button class="photo__open" type="button" tabindex="-1" data-photo="{name}">{pic}</button>'
    if name not in USED: USED.append(name)
    return f'<button class="photo__open" type="button" data-photo="{name}" aria-label="Open photograph: {html.escape(ALT[name])}">{pic}</button>'
def lb_data():
    out={}
    for n in USED:
        m=man[n]; big=[w for w in m['sizes'] if w>=960] or [m['sizes'][-1]]
        # t: the 160px files for the viewer's row of previews, pos: the page's own crop point, which the previews keep
        out[n]={'avif':[[w,f'images/{n}-{w}.avif'] for w in big],'webp':[[w,f'images/{n}-{w}.webp'] for w in big],'jpeg':f'images/{m["jpeg"]}','w':m['width'],'h':m['height'],'alt':ALT[n],
                't':[f'images/{n}-160.avif',f'images/{n}-160.webp'],'pos':POS[n]}
    return json.dumps(out,separators=(',',':'))

# SIZES COUNT THE CROP (2026-10-16). A frame fills with its photograph (object-fit: cover), so a photograph wider than
# its frame is drawn wider than the frame: a 3:2 photograph in a 4:5 frame is drawn 1.875 times the frame's width, and
# its file must be chosen for that width, not the frame's. Every sizes here said the frame's width (and the ring's and
# the sections' said less than that), so on a 2x screen at 1440 the browser picked files stretched a median 1.83x in
# the ring, 1.94x in the sections and 1.61x in the strip, and they were soft. Each photograph now gets its own sizes:
# the frame's width at each breakpoint (measured, see the frames below) times its crop factor.
# A PHONE AT 3x IS SERVED AS 2x: on a phone's screen a 3x photograph is not told from a 2x one at arm's length (Twitter
# measured it, 2019, and capped theirs), and it is 2.25 times the pixels. So at 2.5dppx and over a phone's sizes are
# said two-thirds as large, and the browser picks the file a 2x phone would. Desktops and tablets are never 3x.
def crop(name, frame):   # frame: the frame's height over its width (1 for a circle, 1.25 for 4:5)
    m=man[name]; return max(1.0, frame*m['width']/m['height'])
def px(v): return f'{math.ceil(v)}px'
HI='(min-resolution: 2.5dppx)'
# the strip's frame: eight 12px pitches less its 6px gap up to 959px, 1.25vw pitches to 1679px, then 21px pitches
def strip_sizes(n):
    k=crop(n,1.25)
    return f'(max-width: 959px) and {HI} {px(60*k)}, (max-width: 959px) {px(90*k)}, (max-width: 1679px) calc({10*k:.2f}vw - {px(6*k)}), {px(162*k)}'
# the ring's circle: 19vw to 80px on a phone, then --ring-item's 150, 190 and 220
def ring_sizes(n):
    k=crop(n,1)
    return (f'(max-width: 420px) and {HI} {19*k*2/3:.2f}vw, (max-width: 420px) {19*k:.2f}vw, (max-width: 767px) and {HI} {px(80*k*2/3)}, '
            f'(max-width: 767px) {px(80*k)}, (max-width: 1023px) {px(150*k)}, (max-width: 1279px) {px(190*k)}, {px(220*k)}')
# a section's photograph: the column less its two 20px gutters on a phone, then 560px
def tell_sizes(n):
    k=crop(n,1.25)
    return f'(max-width: 767px) and {HI} calc({100*k*2/3:.2f}vw - {px(40*k*2/3)}), (max-width: 767px) calc({100*k:.2f}vw - {px(40*k)}), {px(560*k)}'

def photo(name, ratio, sizes, lazy=True, hover=False, caption=None, big=False, button=True, ghost=False):
    m=man[name]
    # a ghost copy needs no blurred placeholder: by the time the loop brings it on screen the first copy has fetched
    # the same file, so it paints from cache — and fifteen inline placeholders were 4KB of page for nothing
    bg='' if ghost else f';background-image:url({m["placeholder"]})'
    h=(f'<figure class="photo photo--{ratio}{" photo--hover" if hover else ""}" style="--pos:{POS[name]}{bg}">'
       + picture(name,sizes,lazy,big=big,button=button,ghost=ghost) + (f'<figcaption class="photo__caption">{caption}</figcaption>' if caption else '') + '</figure>')
    return h

# the quote ring: eight shaped photographs. A tilted photograph is scaled 1.45 to fill the rotated square, so it must have
# its subject at the centre and no dark ground: linda-portrait and kids-bw-small read as black shapes there and are out.
RING=['bow-tie-chairs','linda-stage','cast-pose','floor-game','laugh-hat','cast-stage-small','three-men','duo-brick']
ring=''.join(f'<div class="ring__item"><figure class="photo photo--1x1 photo--circle" style="--pos:{POS[n]};background-image:url({man[n]["placeholder"]})">{picture(n,ring_sizes(n))}</figure></div>' for n in RING)


# ---- The reel ----
# A THIN BAND OF PHOTOGRAPHS BETWEEN THE HERO AND THE FIRST SECTION, sliding sideways (2026-10-13: "not a big fan of the
# carousel at the bottom actually maybe a horizonatal band spliting up the hero and the next section"). One row, full
# bleed, drifting on the flow, held by a pointer, never scrubbed; the tight strip he picked (4px apart, 4px corners),
# every photograph 4:5, and no fade at either end. It was four-to-six columns rising, under the hero (2026-10-02) and
# then at the foot (for the evening of 2026-10-13). The row is three copies of one run, so a screen up to twice the
# run's width never sees the loop's seam; the order interleaves the old columns so no two neighbours are one session.
COLUMNS=[
 ['linda-circle','kids-dancing','row-linked-arms'],
 ['blue-shirts','scene-handshake','linda-portrait'],
 ['circle-hands','kids-running','kids-bw-small'],
 ['zoom-group','boy-fist'],
 ['three-teens','conga-line'],
 ['yellow-trousers','bow-ties-wall'],
]
REEL=[n for row in zip(*[c+[None]*(3-len(c)) for c in COLUMNS]) for n in row if n]
_reel_run=lambda ghost: ''.join(f'<li class="reel__item">{photo(n, "4x5", strip_sizes(n), ghost=ghost)}</li>' for n in REEL)
reel=(f'<div class="reel" data-reel role="region" aria-label="From the sessions"><div class="reel__track">'
      f'<ul class="reel__run">{_reel_run(False)}</ul><ul class="reel__run" aria-hidden="true">{_reel_run(True)}</ul>'
      f'<ul class="reel__run" aria-hidden="true">{_reel_run(True)}</ul></div>'
      # THE PAUSE (2026-10-16, his pick of three: WCAG 2.2.2 asks that motion which starts by itself and runs past five
      # seconds can be paused). One quiet control for everything that moves on its own: the strip, the ring, the
      # mark's glint. It stays outside the track, so it does not travel; main.js wires it and remembers the choice.
      f'<button class="reel__pause on-photo" type="button" data-motion-toggle aria-label="Pause motion">'
      f'<svg class="icon icon--pause" aria-hidden="true"><use href="#i-pause"/></svg>'
      f'<svg class="icon icon--play" aria-hidden="true"><use href="#i-play"/></svg></button></div>')

# the hero's mark: THE BRAND'S OWN COLOURS, with a glint of light passing over them. Jayden, 2026-10-12: "I want the
# logo to be like the normal colors maybe with a premium shine instead of being black." So the paths go in as the logo
# file draws them — sky monogram, gold star, the six arcs — and the geometry is emitted a second time, solid white,
# inside a mask, so a narrow band of white light can travel across the mark and only ever touch the mark itself.
_paths = re.findall(r'<path[^>]*/>', logo)
# EVERY PATH IS NAMED FOR ITS COLOUR, so the logo's palette is eight tokens in tokens.css (--logo-*) and one change
# recolours the hero's mark, the curtain's and the footer's together. The fill attribute stays as the file drew it, as
# the fallback. The star is white in the file, drawn for a dark ground; on this light page it has a colour of its own.
LOGO_PART = {'#F0895B': 'orange', '#FB9BC9': 'pink', '#E744E2': 'magenta', '#FEE79B': 'yellow', '#7358FC': 'violet',
             '#51E596': 'green', '#58CDFC': 'sky', 'white': 'star'}
def _tag(p):
    f = re.search(r'fill="([^"]*)"', p).group(1)
    return p.replace('<path ', f'<path class="logo__{LOGO_PART[f]}" ', 1)
assert all(re.search(r'fill="([^"]*)"', p).group(1) in LOGO_PART for p in _paths), 'a logo colour with no name'
_art = ''.join(_tag(p) for p in _paths)
navlogo = re.sub(r'<path[^>]*/>', lambda m: _tag(m.group(0)), navlogo)
# THE HEADER'S GLYPH is the whole DI logo in one colour, the ink: the black-and-white logo (dilogo.svg, the #mark
# symbol), Jayden's call on 2026-10-13 ("the glyph though can we just use the black and white di logo") over the
# coloured "di" monogram it replaced the same hour. The colour lives in the hero's mark; the header's is the ink,
# the way his portfolio's "jb" is.
navglyph = '<svg class="nav__glyph" viewBox="0 0 787 842" aria-hidden="true"><use href="#mark"/></svg>'
# It is drawn in three groups because it moves in three (scene.css, main.js): the people go round, "di" and the star do not.
# It had a band of light passing over it every six seconds until 2026-12-27 ("more like clean and optimized to the new style").
_part=lambda *n: ''.join(_tag(p) for p in _paths if LOGO_PART[re.search(r'fill="([^"]*)"', p).group(1)] in n)
heromark = (f'<svg class="logo logo--hero" viewBox="0 0 787 842" role="img" aria-labelledby="heroLogoTitle">'
            f'<title id="heroLogoTitle">Developmental Improvisation</title>'
            f'<g class="logo__people">{_part("orange","pink","magenta","yellow","violet","green")}</g><g class="logo__di">{_part("sky")}</g>{_part("star").replace("<path ","<path ",1)}</svg>')

# ---- What it is, and who she is ----
# LINDA'S OWN WORDS (2026-12-27), from her old site and the lines she passed for the copy gate. The two sections held Latin
# placeholders from 2026-10-13 until the rebuild: "nice organized text capturing improv and education".
META_DESC="Developmental Improvisation is a new tool for teaching cognitive development and social/emotional understanding using the art of improvisation, designed specifically for the classroom."

# What it is: one line, then the two things it is made of, each in its own place. Improvisation is two chairs, a hat and
# a curtain; education is a desk in the grass. Every thing on the page is a real model that answers the pointer (scenes.py).
half='(max-width: 767px) 92vw, (max-width: 1320px) 46vw, 600px'
about=(f'<section class="about" id="about" aria-labelledby="aboutTitle"><div class="container">'
       f'<div class="head reveal"><h2 class="head__title" id="aboutTitle">What Developmental Improvisation is</h2>'
       f'<p class="head__lead">A new tool for teaching cognitive development and social/emotional understanding through the art of improvisation.</p></div>'
       f'<ul class="cards cards--two reveal--stagger">'
       f'<li class="card card--improv reveal" style="--deep:{deep("improv")}" data-thing-host><div class="card__words"><h3 class="card__name">Improvisation</h3><p class="card__line">Spontaneously imaginative situations that put critical thinking and creative problem-solving to the test.</p></div>{thing("improv", half)}</li>'
       f'<li class="card card--education reveal" style="--deep:{deep("education")}" data-thing-host><div class="card__words"><h3 class="card__name">Education</h3><p class="card__line">Safe, educational, and thrilling exercises and games, built to let students meet the whole range of human behavior.</p></div>{thing("education", half)}</li>'
       f'</ul></div></section>')
FOUNDER=["Educator Linda Kellogg Fulton created Developmental Improvisation out of fifty plus years working in improvisation.",
         "It offers students a unique, beneficial, and fascinating experience-based exploration into the realm of Social Emotional Learning through imaginative excursions and cooperative play."]
founder=(f'<section class="tell" id="founder" aria-labelledby="founderTitle"><div class="container grid tell__row">'
         f'<figure class="tell__figure reveal">{photo("linda-laughing", "4x5", tell_sizes("linda-laughing"), hover=True, big=True)}</figure>'
         f'<div class="tell__copy tell--paint reveal" style="--deep:{deep("chair")}" data-thing-host><h2 class="tell__title" id="founderTitle">Who Linda is</h2>'+''.join(f'<p class="tell__p">{t}</p>' for t in FOUNDER)
         +f'<div class="tell__place">{thing("chair", "(max-width: 899px) 160vw, 700px")}</div></div></div></section>')

# ---- Her work in China: the film (2026-10-16) ----
# Linda was given a film of her work in China (an interview and a workshop, English and Chinese subtitles burned in) and
# Jayden told her it would have a section of its own. It came straight after the quote ring on 2026-10-16; since the
# 3-5-3 went in (2026-11-18) it follows that, on grey: her line, what she teaches, then the film of her teaching it. The same centred stack as the two sections above, the film
# under the words at its own 9:16. Nothing of the film loads until it is asked for, only its poster (its own first
# frame, the title card), and one quiet button plays it with the sound on and hands over to the browser's controls.
# The words beside it are the film's own title (they were a Latin placeholder until 2026-12-27).
# ---- The 3-5-3: what Linda teaches, as things you can touch (2026-12-27) ----
# From her own document, "The 3-5-3": three phases, five pillars and the trifecta. It has been two lines each in plain
# columns ("that looks ugly"), flat drawings, soft renders on tiles ("does not look good or premium"), and it is now what
# he asked for: "physical 3D objects to visualize things", in painted places, answering the pointer.
# IT IS THREE NAMED SETS under a sky of its own. The phases were a pinned caterpillar for a day ("the caterpillar section
# i dont like"), then a ball, blocks and a campfire borrowed from Some Wins: "the phases are things from some wins and they
# don't accurately depict improv". They are the games themselves now, played by the students in Linda's own photographs, cut
# out and stood up in the grass: "just cut out photos from the actual classes ... like it's a cut out in the grass"
# (tools/models/cut.py; the cutting is done on this machine and no child's picture is sent anywhere). The blue-shirts
# picture is not used: a child's name is on a shirt. The pillars are improv's own things: the microphone, the slips out of
# a hat, the costume trunk, the mime at the wall nobody can see, the two masks.
PHASES=[('circle','Phase 1','Games that wake up the brain and build trust.'),
        ('pull','Phase 2','Learning to work off each other, through improv.'),
        ('scene','Phase 3','Free scenes, then talking through every choice.')]
PILLARS=[('mic','Empowerment','Every voice is heard.'),
         ('slips','Spontaneity','No time to second-guess.'),
         ('trunk','Experience','What you live, you keep.'),
         ('mime','Sensory perception','Making the invisible visible.'),
         ('masks','Communication','More than words.')]
third='(max-width: 767px) 92vw, (max-width: 1320px) 31vw, 400px'
def card(a, t, l, sizes): return f'<li class="card card--{a} reveal" style="--deep:{deep(a)}" data-thing-host><div class="card__words"><h4 class="card__name">{t}</h4><p class="card__line">{l}</p></div>{thing(a, sizes)}</li>'
def group(k, name, cards): return f'<section class="set" aria-labelledby="set{k}"><h3 class="set__name reveal" id="set{k}">{name}</h3>{cards}</section>'
method=(f'<section class="method" id="method" aria-labelledby="methodTitle"><div class="place" data-thing-host>{scene("noon", ("sky","cloud","far","meadow","front"), inner=dict(meadow=thing("dance", "(max-width: 767px) 100vw, 900px")))}'
        f'<div class="container place__words reveal"><h2 class="place__title" id="methodTitle">The 3-5-3</h2><p class="place__lead">Three phases, five pillars and a trifecta.</p></div></div>'
        f'<div class="container method__sets">'
        +group(1,'Three phases',f'<ul class="cards cards--three reveal--stagger">'+''.join(card(a,t,l,third) for a,t,l in PHASES)+'</ul>')
        +group(2,'Five pillars',f'<ul class="cards cards--five reveal--stagger">'+''.join(card(a,t,l,third if i<3 else half) for i,(a,t,l) in enumerate(PILLARS))+'</ul>')
        +group(3,'A trifecta',f'<ul class="cards">{card("trifecta","Think it, feel it, trust your gut.","Learning to get all three working together.","(max-width: 767px) 150vw, (max-width: 1320px) 92vw, 1200px")}</ul>')
        +'</div></section>')
# What it all comes to: the schoolhouse in the late sun, a plain name like the other sections have, and Linda's answer. It was "What would you do?" until 2026-12-27, which is what the
# exercises ask, lifted out of the sentence that said so ("I dont really understand the what would you do? title"). Her next sentence is the
# one the picture shows: "students growing in not just their intellect, but also their compassion and instinct". Its end, "prepared for anything life has to offer", closes the page.
breath=(f'<section class="breath" aria-labelledby="breathTitle" data-thing-host>{scene("golden", ("sky","cloud","far","school","front"), inner=dict(school=thing("cast", "(max-width: 767px) 100vw, 700px")))}'
        f'<div class="container breath__words reveal"><h2 class="breath__title" id="breathTitle">What students gain</h2><p class="place__lead">Not just intellect, but also compassion and instinct.</p></div></section>')

FILM=json.load(open(f'{root}/assets/video/linda-china.json'))
FILM_TITLE='From a Student My Teachers Gave Up On to an Educator: How Improv Changed My Life'
_fv='assets/video/linda-china'
china=(f'<section class="tell watch" id="china" aria-labelledby="chinaTitle">'
       f'<div class="container grid tell__row">'
       f'<figure class="tell__figure reveal"><div class="film" data-film style="background-image:url({FILM["placeholder"]})">'
       f'<video class="film__video" controls playsinline preload="none" width="{FILM["width"]}" height="{FILM["height"]}" aria-label="Film: {html.escape(FILM_TITLE)}">'
       f'<source src="{_fv}.mp4?v={V(_fv+".mp4")}" type="video/mp4"></video>'
       f'<picture class="film__poster"><source type="image/avif" srcset="{_fv}-poster.avif?v={V(_fv+"-poster.avif")}"><source type="image/webp" srcset="{_fv}-poster.webp?v={V(_fv+"-poster.webp")}">'
       f'<img src="{_fv}-poster.jpg?v={V(_fv+"-poster.jpg")}" width="{FILM["width"]}" height="{FILM["height"]}" alt="" loading="lazy" decoding="async"></picture>'
       f'<button class="film__play on-photo" type="button" aria-label="Play the film, {FILM["duration"].replace(":", " minute ")} seconds: {html.escape(FILM_TITLE)}">'
       f'<svg class="icon" aria-hidden="true"><use href="#i-play"/></svg></button>'
       f'</div></figure>'
       f'<div class="tell__copy tell--paint reveal"><h2 class="tell__title" id="chinaTitle">Her work in China</h2>'
       f'<p class="tell__p">{FILM_TITLE}</p><div class="tell__place" aria-hidden="true">{view("river", "(max-width: 899px) 180vw, 1000px")}</div></div></div></section>')
LOREM="Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore magna aliqua."
quotes=[LOREM+" Ut enim ad minim veniam, quis nostrud.", "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore.", "Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod."]
# Three cards under the night sky the page ends in. The one in the middle has five stars hung over it on their cords, the way a stage is
# hung; the two beside it are the sky and the words (2026-12-27: "a stylized testimonial section with the stars", then "i think only the
# middle testimonial should have stars"). They are scenery, not a rating, until there are real words here: every card is still marked as
# a placeholder.
night=picture_of('night-sky','(max-width: 1023px) 160vw, 1100px')
stars=f'<div class="voice__stars">{thing("stars", third)}</div>'
pile=''.join(f'<li class="voice{" voice--stars" if i == 1 else ""} on-sky reveal" data-placeholder="true"{" data-thing-host" if i == 1 else ""}><div class="voice__sky" aria-hidden="true">{night}</div>{stars if i == 1 else ""}<p class="voice__quote">{q}</p><div class="voice__who"><div class="voice__name">First Last</div><div class="voice__role">Role, Organization</div></div></li>' for i, q in enumerate(quotes))

form=lambda idp: (f'<form data-newsletter action="[NEWSLETTER_ACTION_URL]" method="post" novalidate><div class="field"><label class="sr-only" for="{idp}-email">Email</label>'
                  f'<input class="input" id="{idp}-email" type="email" name="email" placeholder="Email" autocomplete="email" required>'
                  f'<button class="btn btn--primary" type="submit">Subscribe</button></div><p class="field__message" aria-live="polite"></p></form>')

# THE SHARE CARD AND THE ICONS (tools/build-icons.mjs draws them). A link preview is fetched by a server that has no
# page to resolve a relative address against, so og:image is absolute or iMessage and Slack show no picture: it was
# "assets/og.png" until 2026-10-14. Every one of these files is stamped with its content, like the CSS, because
# vercel.json serves /assets/ immutable for a year and the old dark icon would otherwise stay in every cache that has it.
SITE = 'https://developmentalimprovisation.com'
manifest = {'name': 'Developmental Improvisation', 'short_name': 'DI',
            'icons': [{'src': f'assets/icon-{n}.png?v={V(f"assets/icon-{n}.png")}', 'sizes': f'{n}x{n}', 'type': 'image/png'} for n in (192, 512)],
            'theme_color': '#FFFFFF', 'background_color': '#FFFFFF', 'display': 'browser'}
open(f'{root}/site.webmanifest', 'w').write(json.dumps(manifest, separators=(', ', ': ')) + '\n')

page=f'''<!DOCTYPE html>
<html lang="en" data-di-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Developmental Improvisation — New Tools for Cognitive Development &amp; Emotional Understanding</title>
<meta name="description" content="{html.escape(META_DESC)}">
<link rel="canonical" href="{SITE}/">
<meta name="theme-color" content="#FFFFFF">
<meta name="color-scheme" content="light">
<meta property="og:title" content="Developmental Improvisation">
<meta property="og:description" content="{html.escape(META_DESC)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}/">
<meta property="og:image" content="{SITE}/assets/og.png?v={V('assets/og.png')}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The Developmental Improvisation logo: a circle of children holding hands around the letters di">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/logo/favicon.svg?v={V('assets/logo/favicon.svg')}" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png?v={V('assets/apple-touch-icon.png')}">
<link rel="manifest" href="site.webmanifest?v={V('site.webmanifest')}">
<link rel="preload" href="fonts/inter-variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{u('assets/place/curtain.webp')}" as="image" media="(prefers-reduced-motion: no-preference)">
<link rel="stylesheet" href="css/tokens.css?v={V('css/tokens.css')}">
<link rel="stylesheet" href="css/base.css?v={V('css/base.css')}">
<link rel="stylesheet" href="css/components.css?v={V('css/components.css')}">
<link rel="stylesheet" href="css/home.css?v={V('css/home.css')}">
<link rel="stylesheet" href="css/scene.css?v={V('css/scene.css')}">
<script src="js/curtain.js?v={V('js/curtain.js')}" defer></script>
<script src="js/main.js?v={V('js/main.js')}" defer></script>
<script src="js/things.js?v={V('js/things.js')}" defer></script>
<script src="js/scene.js?v={V('js/scene.js')}" defer></script>
<script src="js/breeze.js?v={V('js/breeze.js')}" defer></script>
<script src="js/somewins.js?v={V('js/somewins.js')}" defer></script>
</head>
<body data-brush="{u('assets/things/brush.webp')}">
<script>(function(){{var h=document.documentElement,c=1;try{{c=sessionStorage.getItem('di:curtain')!=='off'}}catch(e){{}}h.classList.add('js');var n;try{{n=localStorage.getItem('di:newsletter')}}catch(e){{try{{n=sessionStorage.getItem('di:newsletter')}}catch(f){{}}}}if(n==='subscribed')h.classList.add('subscribed');if(c&&!matchMedia('(prefers-reduced-motion: reduce)').matches)h.classList.add('curtaining')}})()</script>
<a class="skip" href="#main">Skip to content</a>
<svg xmlns="http://www.w3.org/2000/svg" style="display:none" aria-hidden="true"><symbol id="mark" viewBox="0 0 787 842">{whitemark_paths}</symbol></svg>
{sprite}

<header class="nav on-paint" id="nav">
  <div class="container nav__bar">
    <a class="nav__brand" href="/" aria-label="Developmental Improvisation, home">{navglyph}Developmental Improvisation</a>
    <nav class="nav__links" aria-label="Primary"><a href="#about" data-label="About">About</a><a href="#method" data-label="The 3-5-3">The 3-5-3</a><a href="#china" data-label="China">China</a><a href="#voices" data-label="Testimonials">Testimonials</a><a href="#contact" data-label="Contact">Contact</a></nav>
    <div class="nav__panel">
      <button class="btn btn--line btn--compact nav__subscribe" type="button" data-open-dialog>Subscribe</button><button class="nav__menu" type="button" data-open-menu aria-expanded="false" aria-controls="menuSheet" aria-label="Menu"><svg class="icon icon--open" aria-hidden="true"><use href="#i-list"/></svg><svg class="icon icon--close" aria-hidden="true"><use href="#i-x"/></svg></button></div>
  </div>
</header>

<main id="main">
  <!-- THE HERO IS A PLACE (2026-12-27: "the site ... broken up by illustrations with painted sky's and nice grasss helping build
       the depth"). A stage in a meadow, in layers that move apart as the page moves. Linda's brief still holds, and is
       easier to keep than it was: one line, one action, and the logo where the actors stand. The logo is the one thing
       on the stage that is not painted ("i don't think the logo should be painted"): the clean mark, as drawn. -->
  <section class="hero" id="top" aria-labelledby="heroTitle">
    {scene("morning", ("sky","cloud","far","stage","front"), lazy=False, inner=dict(stage=kid("leap","8vw")+kid("run","13vw"), front=kid("ties","(max-width: 480px) 170px, (max-width: 1023px) 240px, 20vw")+kid("fist","(max-width: 480px) 110px, (max-width: 1023px) 170px, 13vw")))}
    <div class="hero__mark" data-mark>{heromark}</div>
    <div class="hero__words container">
      <h1 class="hero__title" id="heroTitle">New tools for cognitive development <span class="hero__title__line">&amp;&nbsp;emotional understanding</span></h1>
      <div class="hero__act"><button class="btn btn--primary btn--lg" type="button" data-open-dialog>Sign Up for our Newsletter!</button></div>
    </div>
  </section>

{about}

{founder}


  <section class="section ring" id="quote" aria-label="Quote">
    <div class="container">
      <div class="ring__stage reveal--parts">
        <div class="ring__orbit">{ring}</div>
        <div class="ring__centre"><div class="reveal">
          <blockquote class="ring__text">“Creativity in motion creates knowledge!”</blockquote>
          <p class="ring__who">Linda Kellogg Fulton</p>
        </div></div>
      </div>
    </div>
  </section>

{method}

{breath}

{china}

  <!-- the photographs from the sessions, a film strip sliding sideways: after her film and before what people say of the classes.
       It was straight under the hero until 2026-12-27 ("i think it looks too much right under the hero"): a black band pressed against
       a painting. Here it has the page's white over it and under it, between two quiet sections that had nothing to part them -->
  {reel}

  <!-- a heading of its own (2026-11-19, "the testimonials section ... just dont feel organized"): it was the one section
       with no name, three quotes arriving unannounced. Set as the 3-5-3's head is, so the page's sections are named one way. Her own word for it, from her site
       and her menu: the copy gate allows nothing else -->
  <section class="voices-sec" id="voices" aria-labelledby="voicesTitle">
    <div class="container">
      <div class="head reveal"><h2 class="head__title" id="voicesTitle">Testimonials</h2></div>
      <ul class="voices grid reveal--stagger" aria-label="Testimonials">{pile}</ul>
    </div>
  </section>
</main>

<section class="close" aria-labelledby="newsletterTitle" data-thing-host>
  <!-- The last place is not the first one again (2026-12-27: "footer should be a differnt illustration and 3D model"): an
       open-air theatre at night with everybody gone home, and the ghost light, the one lamp a theatre leaves burning. -->
  {scene("night", ("sky","seats","front"), inner=dict(seats=thing("ghost")))}
  <!-- The closing line and the newsletter: the last thing the page says. The ways to reach Linda moved into the footer
       below it (2026-10-13), which is drawn the way his portfolio's is. -->
  <div class="container"><div class="close__body reveal">
    <div class="close__grid">
      <p class="close__lead">Prepared for anything life has to offer.</p>
      <div class="close__sign">
        <h2 class="close__title" id="newsletterTitle">Sign Up for our Newsletter!</h2>
        {form('nl')}
      </div>
      <!-- a visitor who has already subscribed is not asked again (2026-10-14): the sign-up gives way to this, and every
           Subscribe button on the page goes. The class is set by the head script, before the first paint -->
      <p class="close__done"><svg class="icon" aria-hidden="true"><use href="#i-check"/></svg>Subscribed</p>
    </div>
  </div></div>
</section>

<footer class="foot" id="contact">
  <!-- His portfolio's footer (jaydenbetts.design, 2026-10-13): one hairline the full width of the page, the identity on
       the left, two columns of plain links on the right, 44px rows. -->
  <div class="container foot__top">
    <div class="foot__id">
      <a class="foot__brand" href="#top" aria-label="Developmental Improvisation, back to the top">{navlogo}</a>
      <p class="foot__status">Pre-wiring the brain &amp; educating the heart</p>
      <p class="foot__copy">© 2026 Developmental Improvisation</p>
    </div>
    <nav class="foot__nav" aria-label="Footer">
      <div class="foot__col"><h2 class="foot__head">Menu</h2><a class="foot__link" href="#about">About</a><a class="foot__link" href="#voices">Testimonials</a><button class="foot__link" type="button" data-open-dialog>Newsletter</button></div>
      <div class="foot__col"><h2 class="foot__head">Contact</h2><a class="foot__link" href="mailto:developmentalimprov@gmail.com">Email</a><a class="foot__link" href="tel:+18573523221">Call</a></div>
    </nav>
  </div>
</footer>

<dialog class="lightbox" id="lightbox" aria-label="Photograph">
  <div class="lightbox__stage"><figure class="lightbox__figure"></figure></div>
  <button class="dialog__close lightbox__close" type="button" aria-label="Close"><svg class="icon" aria-hidden="true"><use href="#i-x"/></svg></button>
  <button class="arrow lightbox__prev" type="button" aria-label="Previous photograph"><svg class="icon" aria-hidden="true"><use href="#i-arrow-left"/></svg></button>
  <button class="arrow lightbox__next" type="button" aria-label="Next photograph"><svg class="icon" aria-hidden="true"><use href="#i-arrow-right"/></svg></button>
  <div class="lightbox__rail" role="group" aria-label="All photographs"></div>
  <p class="sr-only lightbox__live" aria-live="polite"></p>
</dialog>
<script type="application/json" id="lbData">{{LBDATA}}</script>

<dialog class="dialog" id="newsletterDialog" aria-labelledby="dialogTitle">
  <button class="dialog__close" type="button" aria-label="Close"><svg class="icon" aria-hidden="true"><use href="#i-x"/></svg></button>
  <svg class="mark" aria-hidden="true"><use href="#mark"/></svg>
  <h2 id="dialogTitle" tabindex="-1">Sign Up for our Newsletter!</h2>
  {form('dlg')}
</dialog>


<div class="curtain" aria-hidden="true" data-cloth="assets/place/curtain.webp?v={V('assets/place/curtain.webp')}">
  <div class="curtain__half curtain__half--l"></div>
  <div class="curtain__half curtain__half--r"></div>
  <svg class="curtain__mark" viewBox="0 0 787 842"><use href="#mark"/></svg>
</div>

<dialog class="sheet" id="menuSheet" aria-label="Menu">
  <div class="sheet__head"><button class="sheet__close" type="button" data-close-menu aria-label="Close"><svg class="icon" aria-hidden="true"><use href="#i-x"/></svg></button></div>
  <nav class="sheet__links" aria-label="Primary"><a href="#about">About</a><a href="#method">The 3-5-3</a><a href="#china">China</a><a href="#voices">Testimonials</a><a href="#contact">Contact</a></nav>
  <button class="btn btn--primary" type="button" data-open-dialog data-close-menu>Subscribe</button>
</dialog>
</body>
</html>
'''
page=page.replace('{LBDATA}', lb_data())
open(f'{root}/index.html','w').write(page)
print('index.html', len(page.splitlines()), 'lines', len(page)//1024, 'KB')
