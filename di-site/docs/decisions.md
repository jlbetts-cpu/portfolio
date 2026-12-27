# What is settled, what has a range, and what is open

Written 2026-10-02, taking the one structural idea from Jayden's own `design.md`
for Strata: **separate the decisions that are final from the ones that are open
to interpretation.**

Everything in `design-system.md` and `BUILD-LOG.md` records WHY. Nothing recorded
**whether it may be reopened**, and the cost of that is on the record:

- The ring was merged into the testimonials on my own reasoning — 880px of ground
  that was 71% empty, three more equal tiles — and had to be reverted in full.
  His words: *"I actually love the creativity and motion section."* The reasoning
  was sound and the decision was not mine to take.
- Gradients were built and rejected twice, coloured dots once, a band twice,
  `<mark>` highlights once, a pleated curtain once. Each is in the log; none was
  marked as closed.

This file is the index of what cannot be changed without asking. `taste.md` is the evidence of how he designs, read from Some Wins.

| | What it means | What to do |
|---|---|---|
| **LOCKED** | He decided it, usually after seeing it both ways. | Do not change it. Do not re-propose it. If new evidence genuinely bears on it, say so in one line and let him answer. |
| **GUIDED** | A rule with a number and a range. The number is argued. | Work inside it. Moving it needs a measurement and a note at the site. |
| **OPEN** | Not decided, or waiting on Linda. | Propose freely. Render alternatives rather than picking one. |

**A measurement does not promote a LOCKED item.** The ring merge measured better
on every number I had and was still wrong.

---

## LOCKED

| Decision | When | His words, or the record |
|---|---|---|
| **The quote ring stays as it is** — eight circular photographs turning around Linda's one line | 2026-09-07 | "I actually love the creativity and motion section"; the merge into testimonials was reverted in full |
| **Her work in China has a section of its own**, after the 3-5-3 (after the quote ring until 2026-11-18), holding the film she was given: its poster is its own first frame, nothing of it loads until it is asked for, one quiet play button in the corner (the centre is the poster's title), then the browser's controls, with the sound on | 2026-10-16 | "I told her we can put it in its own section about her work in china". After the ring, not after "Who Linda is": there, the alternating grounds would have pushed the ring onto white |
| **The 3-5-3 is painted places with real things in them.** The noon meadow with her class in it names the section; then three sets, each named: three phases, five pillars, a trifecta. **The phases are her own classes playing**, cut out of their photographs and stood up in the grass (Phase 1 the circle with Linda in it, Phase 2 the three teenagers, Phase 3 the bow ties on their chairs). The pillars are improv's own things: the microphone, slips out of a hat, the costume trunk, the mime at his wall, the two masks | 2026-12-27 | "just cut out photos from the actual classes to put in there like it's a cut out in the grass"; the ball, blocks and campfire before them were "things from some wins and they don't accurately depict improv"; the caterpillar before those: "the caterpillar section i dont like" |
| **The things are real 3D, drawn live, and painted after they are drawn.** Modelled in Blender, lit in Blender, drawn in WebGL and then gone over with the landscapes' own brush on every frame (`js/things.js`). They answer the pointer, or a tap. **The photographs of people are the exception: they are never painted over, and never retouched** | 2026-12-27 | "make sure the 3D models have the painted effect over them after"; "i do want the objects to react to hover"; "more realistic and less clay like" |
| **No words in the pictures.** Nothing is lettered: not the chair's back, not the compass | 2026-12-27 | "no text in the illustrations remove it from the directors chair"; `paint.mjs` holds it |
| **Words on a painting are white**, 4.5 to 1 or better against the pixels behind them, with at least 24px of sky between the last line and the thing below | 2026-12-27 | "I would want the text to be white on the paint"; "very legible on both mobile and desktop with clear spacing between text and illustrations"; `paint.mjs` |
| **The page ends in a different place from where it starts**: an open-air theatre at night with nobody in it, and a ghost light, the lamp a theatre leaves burning | 2026-12-27 | "footer should be a differnt illustration and 3D model" |
| **The grass and the trees move in the wind** (`js/breeze.js`), under the page's one pause | 2026-12-27 | "I would like the grass and trees to blow with the breeze" |
| **No gradients on the page.** Colour comes from the paintings. The main action is the app's own: white, with a painted blue ring turning round it (`js/somewins.js`). It was liquid ink from 2026-11-17 | 2026-12-27 | "the button should be similar to the somewins main cta where its like white with a ring around it" |
| **No coloured text, no hue as a border, no coloured dot before a label** | settled | the `<mark>` highlights were built and taken out the same day: "i actually dont like the highlights" |
| **One photograph shape**: a 4:5 rectangle on the superellipse corner, and the circle belongs to the ring. In the gallery the corner is 4px (below) | settled | a mixed set of four shapes was built and rejected |
| **The film strip's frames**: 6px of base between them, a 2px corner, every one 4:5. The sections' and the lightbox's single photographs keep the large corner | 2026-10-14 | it was the tight strip (4px apart, 4px corners, "B: tight strip") until it became film |
| **The curtain is cloth, and it opens on every load and every reload.** Modelled as a hanging, painted, and drawn back on a mesh (`js/curtain.js`); none under reduced motion. **The site loads behind it**: every picture, the wind and the objects, then it opens, at five seconds whatever has not come | 2026-12-27 | "i want the curtains to be real on open too"; "make sure the curtains come out with each reload"; "the site should load when the curtains are closed so it doesnt lag load when you are in the site". From 2026-10-16 it waited for the type alone. It was flat and once a session: "it looked a lot cleaner when it wasnt like actually a curtain" |
| **The header is words in the sky, then a clean white sheet.** At the top of the page, white words and an outlined Subscribe with no ground and no edge. From the first turn of a scroll one white sheet comes down behind it on one hairline, and stays, over the paintings too, until the top | 2026-12-27 | "the header should become a clean sheet on scroll". For a few days it left going down, came back going up and turned bare over every painting. "The header also i feel like needs to be redesigned to fit and the ui elements to be cleaner". It was a floating pill with a graded veil from 2026-10-13 |
| **The folder on his computer has one page in it, and that page does everything the site does**, in Safari too. The files that go online are on GitHub, not in the folder | 2026-12-27 | "a lot of the animations dont work from the opened verison"; `tools/gates/folder.mjs` |
| **Every title makes sense on its own.** The schoolhouse is "What students gain", with Linda's answer under it; it was "What would you do?" | 2026-12-27 | "I dont really understand the what would you do? title" |
| **The header goes to every section that has a name**: About, The 3-5-3, China, Testimonials, Contact, in the page's order, the same in the menu. A menu button under 1000px. Each lands its section's title 40 to 58px under the header (a title inside a painting a little lower) | 2026-12-27 | "Make sure the header also makes you be able to go to sections easily" |
| **The header shows where you are**: the section being read is its link in the second weight, with aria-current; no line, dot or colour, and no letter moves | 2026-10-14 | picked from four researched recommendations, after "what other simple elegant things can we add to the site like the strip" |
| **The newsletter is asked for, never pushed**: no popup that opens by itself; a subscriber is not asked again anywhere, and the sign-up becomes "Subscribed" | 2026-10-14 | the same pick (NN/g on modal popups; the closing section already asks) |
| **A photograph opens out of its frame** and closes back into it: one moving box, the page's crop hidden, never a double image; nothing moves under reduced motion | 2026-10-14 | the same pick; "should be like apples photos" |
| **The viewer is Apple Photos'**: a solid near-black stage, quiet translucent controls, a row of every photograph's preview at the foot with the current one opened to its shape and centred; on a phone the photograph runs edge to edge, a finger pages it, and pulled down it closes into its emptied frame | 2026-10-14 | "it should be like apples photos where you can see the previews" |
| **The reader's settings are honoured**: increase contrast raises every control edge to 3:1 or more, reduce transparency makes the viewer's controls solid and the scrim unblurred, larger text never pushes the page sideways. The defaults are untouched | 2026-10-16 | "keep iderating and making the design more researched and polished"; docs/apple-design.md §14, WCAG 1.4.11 |
| **The keyboard is a first-class hand**: the film strip is one tab stop with the arrow keys along it, a focused frame is always fully on screen and the strip holds for it; the ring holds for a focused photograph; a jump of the page (Tab, an anchor) never spins the strip or the ring | 2026-10-16 | "keep iderating and polishing design"; WCAG 2.4.11, the ARIA carousel pattern |
| **One pause for everything that moves by itself**: a 44px white circle with an ink glyph over the strip's right end stills the strip, the ring and the glint, is remembered, and is absent under reduced motion. **Shown only on hover** (a touch on a phone, a keyboard's focus, increase contrast), never at rest: "a little alarming", "maybe only on hover" | 2026-10-16 | picked from three (one quiet pause button / a footer link / leave it); WCAG 2.2.2 |
| **Light only.** No dark theme and no switch; `data-di-theme="light"` is in the markup. It was dark only for one day | 2026-10-13 | "should we just do light mode as well not dark mode?", then, shown both beside his portfolio: "Light only" |
| **What the page is seen by before it opens is light too.** The share card is the hero's mark, whole and in the tuned palette, on white; the home-screen icon and the tab's icon are the "di" monogram in the sky with the gold star, on white and on nothing. The monogram for the icons, as before, because the whole mark's circle of figures is mush at 60pt and at 16px | 2026-10-14 | asked "what other simple elegant things can we add", he picked "Share card + icons" from four |
| **The page answers to its own theme attribute only** (`data-di-theme`). A host's `data-theme` is never read | 2026-10-03 | the claude.ai preview writes `data-theme="dark"`, and keying the dark tokens on it is why dark mode "would not go away" |
| **The testimonials are three cards of night sky, five gold stars hung over the middle one only**, under a heading; every quote on its card's floor. The stars are scenery until there are real words: all three are still placeholders | 2026-12-27 | "a stylized testimonial section with the stars", then "only the middle testimonial should have stars". They were plain tiles from 2026-11-19 |
| **The class in the hero hops when pointed at**, each group by itself, with the same hop as the cut-outs in the cards; the grass over their legs stays still. A tap does it on a phone | 2026-12-27 | "make it so the cutout in the hero also like does the little bounces on hover" |
| **The class stands in the grass round the stage**, cut out, in four small groups at two distances: flat pictures, clear of the words and the mark, the two in front only on a phone. No name on a shirt, and nobody touched inside their own white edge | 2026-12-27 | "adding like the cut outs of the kids cut outs all around in the grass" |
| **Nothing is drawn while the page moves.** An object is its still picture until it is reached for; the wind drops for a scroll. `smooth.mjs` holds it at zero | 2026-12-27 | "okay fix the lags please and loading to be more optimized" |
| **One ground: the page is white from end to end** and the paintings break it. The quote ring was the last tinted band | 2026-12-27 | "the back should just be like the background not that purple color" |
| ~~No cards on the testimonials~~ (reversed 2026-11-19: the testimonials are tiles under a heading, the row above). The footer is his portfolio's: one full-width hairline, the mark, a line and the copyright on the left, Menu (About, Testimonials, Newsletter) and Contact (Email, Call) on the right, 44px rows | 2026-10-13 | "the footer with the clean lines"; "remove the bring to your own school" |
| **The hero mark is the clean logo, never painted, standing in the dark of the stage.** The tuned palette, the star in gold. It arrives with the curtain, then stands still; point at it and the people go once round | 2026-12-27 | "i don't think the logo should be painted"; "maybe like a dark space so the di can actually sit on something"; "update the di logo movement to be more like clean". It was a tilt after the pointer with a glint every six seconds |
| **No grey text.** Every word is in the ink, or in white on a painting; hierarchy is size and weight. Only a field's placeholder and the skip link (inverted) differ | 2026-10-13, 2026-12-27 | "Im not a fan of the grey text"; the layout gate fails on any visible word in another colour |
| **The hero carries no caption.** The mark, the claim and the one action | 2026-10-13 | "Im not a fan of … the small caption under the hero" ("Pre-wiring the brain & educating the heart") |
| ~~Apple's bands, in the logo's violet~~ (the paintings replaced them on 2026-12-27 and the ring, the last one, went white the same day; `--band` is only a tile's ground now). A pure white page, every other section on `--band` edge to edge: Apple's #F5F5F7 until 2026-11-19, now #F4F4FF, the same hue (286 in oklch) with an ounce of the logo's violet ("these grey panels dont really fit the brand ... adding an ounce of color", picked Violet over warm and sky from three rendered pages); the raised and sunken grounds moved with it (the first section, the ring, China, and the closing section with the footer since the 3-5-3 went in on 2026-11-18; the first section, the ring, the testimonials and the footer from 2026-10-16; until then the closing section and the footer were both grey), no gaps between them: the change of ground is the break, and no two sections in a row share one (`film.mjs` checks it) | 2026-10-13 | "lowkey want it to look more apple", then "Grey bands" from a rendered pass. Apple's blue was rendered and not taken: ink stays the only accent |
| **The headline is one colour**, all ink. No half of the claim set a tier down | 2026-10-03 | "why is emotional understanding greyed out … I feel like that should all be black" |
| **Lines in three places only**: under the header's bar, over the footer, and the ring inside an outlined control. Space separates everything else | 2026-10-13 | "the footer with the clean lines"; all lines had gone on 2026-10-03 ("remove the lines") |
| **The hero is the first screen, all of it**, to the pixel. The strip peeked 32 to 80px under it until the strip moved down the page: a peek of nothing is a white bar | 2026-12-27 | "i think it looks too much right under the hero"; it was "you should be able to barely see that its under the hero" (2026-10-03) |
| **The brand in the header is the black-and-white logo and the name**: the whole DI mark, 28px, in the ink. The colour lives in the hero's mark | 2026-10-13 | "the glyph though can we just use the black and white di logo" (over the coloured "di" monogram tried first; the name alone from 2026-10-03) |
| **The hero has no container either** | 2026-10-02 | "does the hero really need to be in a container I feel like less is so much more" |
| **The hero is simple, with the logo prevalent.** No gallery of drifting images in it | 2026-09-29, Linda | "far too busy too many images a much more simple hero would do wonders" |
| **The about is two sections** — what Developmental Improvisation is, and who Linda is | 2026-09-29, Linda | — |
| **One face: Inter**, 400 and 600, his portfolio's pair (500/700 for the dark day, 400/700 before), with its optical-size axis (display design at 32px and up). It replaced Geist (2026-09-29), which replaced Jost and Plus Jakarta Sans | 2026-10-12 | "i dont think I like the font I think id prefer inter"; weights "2 portfolio pair", 2026-10-13 |
| **The film strip is between her film from China and the testimonials**, with the page's white over it and under it, the same on both sides, and touches no painting | 2026-12-27 | "can we move it somewhere else i think it looks too much right under the hero" |
| **The photographs are a film strip** (between the hero and the first section until 2026-12-27): 35mm film, the frames on a near-black base 6px apart, eight sprocket holes to a frame along both edges (the page's white showing through), sliding sideways; 218px at 1440 and 143 on a phone, full bleed | 2026-10-14 | "a horizonatal band spliting up the hero and the next section", "make the band a little thicker", "I would love if it was designed kinda like a film strip" |
| **The reel keeps one shape.** Every photograph in it is 4:5 | 2026-10-02 | asked with the reference's mixed-height grid beside it: "Keep one shape" |
| **The reel drifts on its own and can also be moved by hand.** A sideways swipe on a trackpad (or shift and the wheel), a mouse drag and a finger moving sideways move it one to one; a drag let go with speed glides on at Apple's scroll deceleration (0.998 a ms) and the drift takes it back. **An up-and-down wheel or finger over it still scrolls the page and never the row**, a drag never opens a photograph, a tap still does. This replaces "the reel cannot be scrubbed by hand" (2026-10-02, "you cant like manually scroll through like the old version I like how it fades"), reopened by his own ask | 2026-10-14 | "make it so you are able to horizonatal scroll on the film strip carousel if you want" |
| **No statistics under the newsletter button** | 2026-10-02 | "take out the statistics under the sign up for newsletter" |
| **Sections breathe.** `--section-y` between sections, never a tile gap | 2026-10-02 | "the spacing of the site feels so cramped not premium" |

---

## GUIDED

| Rule | The number | The range | Where it lives |
|---|---|---|---|
| Type floor | **15px** | nothing under it but a glyph inside a shape; Strata says 15pt and the page now matches it | `--fs-caption`, `--fs-small` |
| Press | **.92 / .97 / .985** | by size: a one-glyph circle or a logo, a word, a photograph (`--press-*`). One depth per size class, never per control | `tokens.css` |
| Type weights | **400 / 600** | two, and no third: his portfolio's Regular and Semibold. The layout gate fails on any third weight | `tokens.css`, `layout.mjs` |
| Controls | **a pill on the superellipse** | every button and field: radius at least half the height, `corner-shape` the page's, as his portfolio's `.ctl` | `base.css`, `layout.mjs` |
| The main action | **white, with a painted blue ring**, ink type. The nav's Subscribe is outlined, the one secondary action | Some Wins' main button, 2026-12-27; liquid ink from 2026-11-17 | `components.css`, `somewins.js` |
| The sections | **Some Wins' tiles**: the words in one surface (headline at its top, paragraphs straight under it) and the photograph or film filling the next, 7/5 on a 12-column grid (China 8/4), an 8px gutter (16 from 760), Some Wins' 20px corner; a tile is the other ground, white on a grey band and grey on white. They stack on a phone, words first | it was Apple's centred stack (2026-10-13) until 2026-11-17, picked as "Tile sections" | `home.css` |
| Display scale | **72px** claim (40 on a phone), Semibold, -0.022em. **Sections' headlines are Some Wins' size: 26 to 32px**, -0.02em, 1.22 leading (they were Apple's 56). The closing line is the statement at 28 to 36 | the claim's 72 is his pick of a rendered pass (2026-10-26); the sections came down 2026-11-17, picked as "Smaller headlines" | `--fs-display`, `--fs-h1` |
| Reading sizes | `--fs-read` **17 on 25.5** for the sections' copy, Some Wins' body, left-aligned in its tile; `--fs-quote` 23px for the quotes | it was 21 on 30 centred under a 56px headline until 2026-11-17 | `tokens.css` |
| Section rhythm | `clamp(80px, 8vw, 168px)`, ring at 1.4× | 115px at 1440 measured | `base.css` |
| Gutter | `clamp(20px, 3.4vw, 64px)` | 49px at 1440; under 30 reads as a brochure | `--gutter` |
| Column | **1200px** of content (120px in from each edge at 1440) | his portfolio's column (2026-10-13). It was 1720 wide, answering "small spacing from the outer edge" for cards that went in v21 | `--page-max` |
| Contrast | 4.5:1, measured on the ground it sits on; on a painting, against the lightest 2% of the pixels behind it | 4.78 is the lowest at six sizes (2026-12-27) | `contrast.mjs`, `paint.mjs` |
| Targets | 44px, measured not declared | one exemption: inline prose links | `targets.mjs` |
| Motion | 6 rungs: 100 / 160 / 240 / 280 / 360 / 500 | hover arrives in 160 and leaves in 240 | `--dur-*`, `--t` |
| Reel speed | `--reel-px` 11 per degree, 41px/s at rest (42 measured) | the flow is the ring's too, so the two keep one tempo | `tokens.css`, `main.js` |
| Reel edges | **cut clean**, no fade: the screen's edge is the row's | "remove the blur" … "the carousel fade too" (2026-10-13) | `home.css`, `reel.mjs` |
| Mark | arrives in 1.4s, goes round in 1.5s, then nothing | 3 to 1 or better for every colour on the dark behind it | `main.js`, `mark.mjs` |
| Ring geometry | eight items at 0.765r apart; the quote fits a rectangle inscribed in `2r − item` | on a phone, r = min(token, 50vw − item/2 − 12px) and the item is `clamp(60px, 19vw, 80px)`: every circle whole on the screen | `home.css`, `tokens.css` |
| Phone | touch is not a narrow desktop: hover only inside `(hover: hover)`, fields 16px, the closing field is not a panel below 768 | — | `mobile.mjs` |
| Colour | the photographs, the mark and the paintings; the page itself stays white with ink type | it was "the photographs and the mark, nothing else" until the paintings | `tokens.css` |

---

## OPEN

| Thing | Status |
|---|---|
| **The body copy** of both sections | Linda's own words, from her old site, since 2026-12-27. Hers to change. |
| **Three testimonials** | Placeholder. Needs a name, a role and a short quote each. |
| **The newsletter endpoint** | `[NEWSLETTER_ACTION_URL]`. Mailchimp, a form, or her inbox — her call. |
| **The phone number** | (857) or (877), never confirmed. |
| **Which class photographs may be used** | The cut-outs show children. They were cut on the build machine and sent nowhere, and `blue-shirts` is left out of them because a child's name is on a shirt. Linda should confirm she has permission for each one before the site is public. |
| **A second photograph for the sections** | Both are strong; if Linda's copy is short, 4:5 may want to become 3:2. |

---

## Some Wins, carried over (2026-11-17)

Jayden: *just like the materials and like structurally I feel like somewins is stronger ... i like the idea of adding the fades and like just making it feel more like the somewins app but obviously developmental improv.* Not a redesign: the layout, the ring, the film strip, the pill, the mark and the light page all stay DI. He picked all eight from a list:

| Picked | What it is here | Where |
|---|---|---|
| Scroll fades | Some Wins' rise: 16px and a fade over 800ms on its ease `cubic-bezier(.2,.7,.2,1)` (was 28px over 900/1100ms); the China film grows from 92% as it comes up the screen | `base.css`, `home.css`, `somewins.js` |
| Tile sections | About, Linda and China as Some Wins tiles (see GUIDED, The sections); the paragraphs sit straight under the headline (on the tile's floor for one round: "i dont like how far the text sits down on every panel") | `home.css` |
| Word-by-word statement | "Prepared for anything life has to offer." lights from the quiet ink to the ink word by word as it is read; whole in the ink without script or with reduced motion | `home.css`, `somewins.js` |
| Smaller headlines | sections 26-32px; the claim stays 72 | `tokens.css` |
| Liquid drawings | the 3-5-3's drawings in the app's `blockMesh`; strokes stay flat. **Superseded the same day** by the 3D renders; the liquid now wears only the main action | `somewins.js` |
| Header sheet | one white layer that slides down behind the words, 280ms | `components.css` |
| Liquid ink buttons | the main action in the app's `inkMesh` | `components.css`, `somewins.js` |
| Glass controls | the strip's pause and the film's play in Some Wins' light glass; the viewer's arrows and close in the same glass, dark | `home.css`, `components.css` |
