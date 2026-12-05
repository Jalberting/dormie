"""Original Dormie SVG pixel artwork, reproducible with Python standard library."""

from pathlib import Path
import random

OUT = Path(__file__).resolve().parents[1] / "app/static/assets"
OUT.mkdir(parents=True, exist_ok=True)


def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" shape-rendering="crispEdges">{body}</svg>'


def rect(x, y, w, h, c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'


def path(d, c):
    return f'<path d="{d}" fill="{c}"/>'


# Four full-body, neutral casual-clothing sprites in a consistent original style.
for i, (skin, hair, coat, shade, pants) in enumerate(
    [
        ("#e7ae79", "#493027", "#697044", "#454d35", "#45413c"),
        ("#bc875d", "#322c29", "#d8c39f", "#ad926f", "#75654c"),
        ("#d59b69", "#382c25", "#bd9650", "#8c683e", "#444c47"),
        ("#bd8259", "#422d25", "#71805a", "#495b43", "#c3ae8a"),
    ]
):
    b = ""
    # silhouette / chunky pixel outline
    b += path(
        "M24 6h18v4h7v7h4v19h-5v9h-5v5h8v6h5v38h-6v7h-3v29h4v8H31v-7h-2v7H9v-8h4v-29H8v-8H4V59h5v-8h11v-7h-6v-9h-4V19h5v-8h9z",
        "#342a23",
    )
    if i == 1:
        b += path("M17 12h27v7h7v41h-8V42H18v18H9V22h8z", hair)
    b += rect(18, 20, 27, 22, skin) + rect(23, 39, 16, 10, skin)
    b += rect(19, 34, 4, 5, "#d08e64") + rect(40, 34, 4, 5, "#d08e64")
    b += (
        rect(24, 27, 3, 5, "#342a23")
        + rect(37, 27, 3, 5, "#342a23")
        + rect(22, 25, 6, 2, hair)
        + rect(36, 25, 6, 2, hair)
        + rect(30, 37, 7, 2, "#a55c43")
        + rect(33, 32, 2, 2, "#ca895f")
    )
    b += path("M17 13h7V8h16v5h7v8h-5v-4h-7v6h-8v-4h-6v6h-6z", hair)
    b += rect(24, 11, 8, 3, "#6f4932") + rect(38, 15, 5, 3, "#6f4932")
    if i == 0:
        # Short textured curls and a distinct olive overshirt.
        for x, y in [(18, 9), (25, 5), (33, 6), (41, 9), (15, 16), (45, 16)]:
            b += rect(x, y, 5, 4, hair)
        b += (
            rect(15, 55, 5, 31, "#56643e")
            + rect(42, 54, 5, 32, "#56643e")
            + rect(28, 62, 9, 2, "#f0dfbd")
            + rect(28, 76, 9, 2, "#f0dfbd")
            + rect(26, 52, 2, 28, "#4b5937")
            + rect(40, 52, 2, 28, "#4b5937")
        )
    if i == 1:
        # Soft, shoulder-length swept hair; layered cardigan details.
        b += path("M14 16h5v28h-4v15H9V26h5zM44 18h5v28h-4v14h-6V45h5z", hair)
        b += (
            rect(17, 54, 4, 30, "#c5af87")
            + rect(42, 54, 4, 30, "#c5af87")
            + rect(29, 60, 7, 2, "#927c5f")
            + rect(29, 72, 7, 2, "#927c5f")
            + rect(29, 83, 7, 2, "#927c5f")
        )
    if i == 2:
        b += (
            path("M20 25h12v2h3v-2h11v10H35v-6h-3v6H20z", "#342a23")
            + rect(22, 27, 8, 6, skin)
            + rect(37, 27, 7, 6, skin)
            + rect(25, 28, 2, 4, "#302c27")
            + rect(39, 28, 2, 4, "#302c27")
        )
        b += (
            rect(15, 58, 7, 2, "#a98243")
            + rect(42, 58, 6, 2, "#a98243")
            + rect(28, 62, 9, 2, "#ead7b2")
            + rect(28, 75, 9, 2, "#ead7b2")
            + rect(25, 98, 5, 15, "#363e3a")
            + rect(34, 98, 5, 15, "#363e3a")
        )
    if i == 3:
        b += (
            path("M17 11h24v5h7v8H15v-7h2z", "#b8aa7d")
            + rect(37, 21, 17, 4, "#817953")
            + rect(25, 14, 8, 4, "#7b7752")
        )
        b += (
            rect(15, 55, 5, 32, "#5f7048")
            + rect(43, 55, 5, 32, "#5f7048")
            + rect(28, 61, 9, 2, "#e8d5b2")
            + rect(28, 75, 9, 2, "#e8d5b2")
            + rect(27, 52, 2, 30, "#46583f")
            + rect(39, 52, 2, 30, "#46583f")
        )
    b += path("M17 49h9l6 5 7-5h7v7h6v30h-6v10H13V85H8V60h5v-7h4z", coat)
    b += (
        path("M24 46h16l4 5-9 10h-7L18 51z", "#f0dfbd")
        + rect(28, 57, 9, 34, "#dfc9a1")
        + rect(30, 62, 5, 2, "#ac926c")
        + rect(30, 70, 5, 2, "#ac926c")
    )
    b += (
        rect(12, 60, 5, 23, shade)
        + rect(43, 59, 5, 26, shade)
        + rect(18, 72, 8, 9, shade)
        + rect(39, 72, 7, 9, shade)
    )
    b += (
        rect(12, 87, 7, 8, skin)
        + rect(44, 87, 6, 8, skin)
        + rect(21, 57, 2, 11, "#a08d66")
        + rect(40, 57, 2, 11, "#a08d66")
    )
    b += (
        path("M17 96h27v30H33v-22h-5v22H17z", pants)
        + rect(17, 104, 6, 10, shade)
        + rect(39, 104, 5, 10, shade)
    )
    b += (
        rect(16, 125, 12, 6, "#bca487")
        + rect(33, 125, 13, 6, "#bca487")
        + rect(12, 131, 16, 4, "#f4e6cb")
        + rect(33, 131, 17, 4, "#f4e6cb")
    )
    b += rect(18, 127, 9, 2, "#f4e6cb") + rect(35, 127, 9, 2, "#f4e6cb")
    OUT.joinpath(f"resident-{i}.svg").write_text(svg(64, 142, b))
    # Profile portrait uses the original head artwork in a compact square view.
    head = "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"8 2 48 48\" shape-rendering=\"crispEdges\">" + b + "</svg>"
    OUT.joinpath(f"resident-head-{i}.svg").write_text(head)

# Room rendered on a low-resolution pixel grid with deterministic texture.
rng = random.Random(187)
b = rect(0, 0, 480, 290, "#d8b58a")
for y in range(0, 180, 12):
    for x in range(0, 480, 12):
        b += rect(
            x, y, 12, 12, rng.choice(["#d8b58a", "#d5b186", "#dbb990", "#d7b38a"])
        )
b += rect(0, 178, 480, 112, "#bb885f")
for y in range(180, 290, 14):
    b += rect(0, y, 480, 2, "#956746") + rect(0, y + 2, 480, 2, "#d5a276")
    for x in range((y % 3) * 25, 480, 74):
        b += rect(x, y, 2, 14, "#a4724f")
# timber
for x in [4, 110, 364, 470]:
    b += rect(x, 0, 7, 184, "#8d623e") + rect(x + 1, 0, 2, 181, "#b58859")
b += (
    rect(0, 0, 480, 9, "#694b34")
    + rect(0, 9, 480, 4, "#aa7a4d")
    + rect(0, 173, 480, 6, "#8d623e")
)
# window trees/clouds
b += rect(164, 23, 154, 109, "#78583c") + rect(169, 28, 144, 96, "#a7c6c4")
for x, y in [(175, 45), (234, 36), (280, 55)]:
    b += path(f"M{x} {y}h8v-5h15v5h8v8h-31z", "#f6e8cb")
for x, y in [(170, 80), (205, 92), (260, 78), (293, 91)]:
    b += (
        rect(x + 8, y + 8, 4, 38, "#8c7549")
        + path(f"M{x} {y}h8v-7h17v7h8v20h-8v6h-17v-6h-8z", "#7f9655")
        + rect(x + 4, y, 15, 9, "#a4b369")
    )
for x in [169, 216, 264, 310]:
    b += rect(x, 28, 4, 99, "#8b6743")
b += rect(169, 73, 144, 5, "#8b6743") + rect(159, 129, 166, 6, "#ae7b4b")
# beds on both edges
for x in [-8, 410]:
    b += rect(x, 56, 74, 139, "#64472e") + rect(x + 4, 60, 66, 129, "#a67546")
    for y in [85, 148]:
        b += (
            rect(x + 5, y, 62, 16, "#ece0c5")
            + rect(x + 28, y + 3, 39, 13, "#a6a18c")
            + rect(x + 28, y + 6, 39, 3, "#c9c2a6")
            + rect(x + 7, y - 2, 19, 9, "#fff1d4")
            + rect(x + 4, y + 16, 66, 7, "#865934")
        )
    for xx in [x + 1, x + 67]:
        b += rect(xx, 52, 6, 150, "#78502e") + rect(xx + 1, 53, 2, 148, "#ba8950")
    b += rect(x + 49, 69, 4, 127, "#62462d")
    for y in range(76, 196, 18):
        b += rect(x + 47, y, 17, 3, "#9b6f40")
# bookcases
for x in [74, 335]:
    b += rect(x, 112, 47, 71, "#775237") + rect(x + 4, 116, 39, 63, "#513e2d")
    for y in [119, 147]:
        for xx in range(x + 6, x + 41, 6):
            hh = rng.randrange(14, 24)
            b += rect(
                xx,
                y + 24 - hh,
                4,
                hh,
                rng.choice(["#7a855c", "#d1b17c", "#9c6f4d", "#a3aaa0"]),
            ) + rect(xx, y + 25 - hh, 4, 2, "#dfcba6")
        b += rect(x, y + 24, 47, 4, "#ac7c4b")
# corkboard and wall art
b += (
    rect(127, 39, 26, 39, "#795738")
    + rect(130, 42, 20, 33, "#ede0b5")
    + rect(135, 49, 10, 13, "#80946a")
    + rect(138, 54, 4, 12, "#c5ac77")
)
b += (
    rect(331, 35, 29, 48, "#8e603b")
    + rect(334, 38, 23, 42, "#b19060")
    + rect(338, 45, 16, 9, "#efdfbc")
    + rect(336, 61, 11, 12, "#dfc89d")
)
# rug
b += (
    path("M126 205h230l44 60H79z", "#897c4c")
    + path("M132 209h218l38 51H91z", "#d7c497")
    + path("M136 213h210l31 42H102z", "#a8a071")
)
for x in range(116, 365, 12):
    b += rect(x, 250, 5, 2, "#c5b88c")
# potted plants
for x, y in [(86, 98), (345, 98), (131, 156), (320, 158), (26, 233), (441, 237)]:
    b += (
        rect(x, y, 15, 4, "#90613c")
        + rect(x + 2, y + 4, 11, 15, "#b78b53")
        + rect(x + 4, y + 4, 3, 13, "#cca06a")
    )
    b += rect(x + 7, y - 22, 2, 24, "#586a3d")
    for dx, dy in [(-6, -12), (4, -20), (-4, -25), (5, -6)]:
        b += path(f"M{x+dx} {y+dy}h8v-3h5v9h-5v3h-8z", "#647c43") + rect(
            x + dx + 2, y + dy, 6, 3, "#95a35c"
        )
# pendant
b += (
    rect(238, 9, 2, 11, "#68503a")
    + path("M230 20h19v4h5v5h-29v-5h5z", "#b7894c")
    + rect(228, 29, 24, 3, "#f0d295")
)
# foreground tables
b += (
    rect(0, 270, 71, 9, "#8c603c")
    + rect(0, 266, 74, 5, "#c49663")
    + rect(424, 270, 56, 20, "#805937")
    + rect(420, 266, 60, 6, "#bb8e58")
)
# Detailed shared study corner, laundry supplies and lived-in seating.
b += (
    rect(185, 143, 72, 30, "#795537")
    + rect(181, 138, 80, 8, "#c2945e")
    + rect(190, 147, 62, 4, "#dfbd86")
)
b += (
    rect(194, 151, 8, 18, "#4e4639")
    + rect(207, 151, 12, 18, "#6e7c59")
    + rect(222, 151, 8, 18, "#a3764d")
    + rect(235, 151, 14, 16, "#d9c49a")
)
b += (
    rect(196, 174, 5, 32, "#795537")
    + rect(244, 174, 5, 32, "#795537")
    + rect(209, 174, 5, 31, "#795537")
)
b += (
    rect(275, 172, 35, 24, "#687448")
    + rect(270, 168, 44, 9, "#82915b")
    + rect(279, 195, 4, 16, "#725238")
    + rect(300, 195, 4, 16, "#725238")
)
b += rect(280, 162, 20, 5, "#855d3d") + rect(285, 154, 10, 8, "#dec99d")
# Chore board with visual marks rather than baked-in UI copy.
b += rect(374, 40, 39, 34, "#79583b") + rect(378, 44, 31, 26, "#f0dfbb")
for y in (49, 57, 65):
    b += (
        rect(382, y, 4, 4, "#58783d")
        + path(f"M383 {y+2}l2 2 4-5 2 2-6 7-4-4z", "#58783d")
        + rect(393, y + 1, 12, 2, "#aa8b5b")
    )
# Shared laundry basket and neatly stored cleaning tools.
b += rect(333, 201, 22, 18, "#e3d4b2") + rect(331, 198, 26, 5, "#8c704f")
for x in range(335, 355, 5):
    b += rect(x, 205, 2, 10, "#b49e78")
b += (
    rect(358, 177, 3, 41, "#8c633f")
    + path("M353 176h12v5h-12z", "#c7a45f")
    + rect(361, 211, 15, 7, "#a47b4f")
)
# Warm lamp on the shared table.
b += (
    rect(390, 146, 3, 22, "#70513a")
    + path("M382 145h18v4h-18zM385 140h12v5h-12z", "#d2a65d")
    + rect(385, 149, 13, 2, "#f5df9b")
)
OUT.joinpath("dorm-room.svg").write_text(svg(480, 290, b))
# Isometric welcome dorm vignette, composed from the same palette and room details.
b = (
    path("M20 109L178 30l158 79v132l-158 80L20 241z", "#73583e")
    + path("M20 109L178 30v137L20 241z", "#dfcca9")
    + path("M178 30l158 79v132l-158-74z", "#d3ba94")
    + path("M20 241l158-74 158 74-158 80z", "#bd8c5f")
)
for y in range(180, 290, 16):
    b += path(f"M{20+(y-180)*1.4} {241+(y-180)*.5}l145-70 3 2-145 70z", "#d6ae7f")
b += (
    path("M208 63l83 42v65l-83-42z", "#72573c")
    + path("M214 72l71 36v50l-71-36z", "#a0c2bc")
    + path("M245 88l5 2v51l-5-2z", "#72573c")
)
b += (
    path("M35 131l74-37 53 26-74 37z", "#eee1bf")
    + path("M35 131v58l53 27v-59z", "#a9774b")
    + path("M88 157l74-37v59l-74 37z", "#8d6746")
)
b += path("M38 126l71-35 47 24-71 35z", "#a4aa89") + path(
    "M40 124l23-12 45 23-23 12z", "#f7e8cc"
)
b += (
    path("M121 217l74-37 53 26-74 37z", "#7c8b50")
    + path("M121 217v26l53 27v-27z", "#596841")
    + path("M174 243l74-37v26l-74 38z", "#6b7b4a")
)
b += (
    path("M222 245l42-21 42 21-42 21z", "#dcaf70")
    + path("M222 245v7l42 21v-7z", "#956b43")
    + path("M264 266l42-21v7l-42 21z", "#785735")
)
b += rect(264, 198, 3, 29, "#566b38") + path(
    "M251 206h13v-14h10v13h12v9h-14v12h-10v-12h-11z", "#6f8845"
)
# Add a high bunk silhouette, book cubbies, wash basin, rug weave and laundry props.
b += path("M29 86h58v7H29zM31 93h5v75h-5zM81 93h5v75h-5zM36 103h45v20H36z", "#775137")
b += (
    path("M37 105h43v13H37z", "#f2e8d1")
    + path("M39 102h14v8H39z", "#c7b999")
    + path("M37 126h43v12H37z", "#e4d8bd")
)
b += path("M42 121h7v14h-7zM53 121h8v14h-8zM65 121h10v14H65z", "#8e6745")
b += path("M278 134h42v43h-42z", "#775237") + path(
    "M282 138h34v16h-34zM282 158h34v15h-34z", "#c8ae7b"
)
b += path(
    "M286 140h5v11h-5zM294 139h6v12h-6zM303 141h8v10h-8zM286 160h7v10h-7zM297 161h5v9h-5zM306 159h6v11h-6z",
    "#7a835c",
)
b += path("M218 188h45l21 11-45 23-21-11z", "#7f754c") + path(
    "M221 190l20 10 40-20 3 3-42 22-23-12z", "#e6d7b3"
)
b += path("M202 259h22v14h-22zM198 255h30v5h-30z", "#72513a") + path(
    "M203 260h20v9h-20z", "#d7c8a7"
)
b += path("M302 227h15v12h-15zM300 224h19v4h-19z", "#e8d8b5")
OUT.joinpath("welcome-room.svg").write_text(svg(356, 340, b))


# P6-01 full-scene welcome environments. These are decorative room/courtyard art;
# branding, resident access, messaging and the START control remain live HTML.
def welcome_landscape():
    b = '<defs><linearGradient id="ls-sky" x2="0" y2="1"><stop stop-color="#b8cbc1"/><stop offset=".7" stop-color="#e4dfbd"/><stop offset="1" stop-color="#c7c98f"/></linearGradient><pattern id="ls-floor" width="96" height="48" patternUnits="userSpaceOnUse"><path d="M0 0H96M0 0v48M48 0v48" fill="none" stroke="#946b49" stroke-width="3"/><path d="M4 5h40M53 5h38" stroke="#e3bd87" stroke-width="3"/></pattern></defs>'
    b += rect(0, 0, 1440, 900, "url(#ls-sky)")
    # Courtyard hills, cloud banks and pixel canopy layers.
    b += path(
        "M0 327Q170 235 360 315T720 300T1080 318T1440 270V570H0Z", "#98a979"
    ) + path("M0 386Q210 308 410 380T820 350T1230 385T1440 350V600H0Z", "#7e9560")
    for x, y in [
        (65, 300),
        (190, 340),
        (1240, 305),
        (1370, 335),
        (420, 360),
        (1010, 354),
    ]:
        b += (
            rect(x + 20, y + 58, 14, 115, "#70543a")
            + path(
                f"M{x+15} {y+62}h-20v-24h12v-21h18v-20h28v14h18v24h17v29h-18v22h-50z",
                "#536d43",
            )
            + path(f"M{x+1} {y+25}h20v-13h29v12h18v25h-18v15h-49z", "#758f51")
            + rect(x + 16, y + 15, 18, 12, "#91a85c")
        )
    for x, y, s in [(98, 118, 1), (570, 84, 0.72), (1150, 138, 0.8)]:
        b += path(f"M{x} {y+18*s}h32v{-12*s}h58v{12*s}h38v{22*s}h-128z", "#f8eed5")
    # Full cutaway common room with deep wall, windows and warm trim.
    b += (
        path("M110 293L720 180l610 113v343H110Z", "#dfcba6")
        + path("M110 293L720 180v343H110Z", "#e9d8b8")
        + path("M720 180l610 113v343H720Z", "#d4bd96")
    )
    b += (
        rect(110, 286, 1220, 17, "#87613e")
        + rect(110, 303, 1220, 8, "#b18757")
        + rect(110, 524, 1220, 17, "#87613e")
        + rect(110, 541, 1220, 8, "#b18757")
    )
    # Large courtyard window with leafy view and chunky timber mullions.
    b += (
        rect(479, 298, 468, 208, "#705238")
        + rect(491, 310, 444, 184, "#a9c7bd")
        + path("M491 440Q602 370 692 429T935 400V494H491Z", "#849d5b")
        + path("M491 459Q596 407 708 461T935 438V494H491Z", "#6d874d")
    )
    for x, y in [(515, 400), (610, 384), (714, 402), (820, 378), (886, 399)]:
        b += (
            rect(x + 9, y + 27, 8, 64, "#806644")
            + path(f"M{x} {y+31}h8v-17h19v-13h29v15h14v26h-14v14h-46z", "#60794a")
            + rect(x + 24, y + 4, 17, 12, "#8fa75f")
        )
    for x in (624, 776):
        b += rect(x, 310, 11, 184, "#78583a")
    b += rect(491, 398, 444, 10, "#78583a")
    # Wall shelves, framed art and a useful, visibly shared chore board.
    b += (
        rect(175, 348, 205, 12, "#7b5739")
        + rect(185, 315, 185, 34, "#aa8251")
        + rect(195, 320, 36, 28, "#6f8056")
        + rect(240, 317, 42, 31, "#c7aa73")
        + rect(291, 322, 28, 26, "#8e6443")
        + rect(329, 317, 33, 31, "#ddd0ae")
    )
    b += rect(1048, 329, 165, 178, "#78573a") + rect(1060, 341, 141, 154, "#e9d9b6")
    for y in (370, 410, 450):
        b += (
            rect(1075, y, 16, 16, "#58783d")
            + path(f"M1077 {y+7}l5 5 10-12 5 4-14 17-10-10z", "#f8f0d8")
            + rect(1111, y + 6, 73, 5, "#a38a5c")
        )
    b += (
        rect(105, 363, 60, 83, "#86613f")
        + rect(112, 370, 46, 69, "#efe2c1")
        + path("M127 386h16v23h-16z", "#9aa870")
    )
    # Isometric floor and distinct boards/rug.
    b += (
        path("M0 561H1440V900H0Z", "#b98a62")
        + rect(0, 570, 1440, 330, "url(#ls-floor)")
        + path("M190 695H1248L1406 900H40Z", "#81794d")
        + path("M221 705H1214L1350 900H92Z", "#d5c494")
        + path("M252 716H1187L1292 900H148Z", "#b6aa78")
    )
    # Bunks, layered bedding, stair and under-bed storage, placed at room edges.
    b += (
        rect(120, 352, 230, 284, "#6b4c32")
        + rect(133, 363, 204, 102, "#d4c19b")
        + rect(142, 375, 180, 70, "#f4e6c8")
        + rect(142, 375, 80, 30, "#a9ac8c")
        + rect(133, 466, 204, 114, "#b48b5d")
        + rect(141, 476, 188, 72, "#eee2c8")
        + rect(141, 476, 84, 31, "#aaa78d")
        + rect(120, 344, 16, 300, "#765334")
        + rect(334, 344, 16, 300, "#765334")
    )
    for y in (354, 462):
        b += rect(120, y, 230, 10, "#a77c4b")
    b += (
        rect(160, 582, 22, 46, "#7b5939")
        + rect(304, 582, 22, 46, "#7b5939")
        + rect(164, 556, 142, 25, "#8f6844")
    )
    # Study desk and chair, lamp, books and laundry on right foreground.
    b += (
        rect(1046, 565, 250, 25, "#865e3d")
        + rect(1073, 590, 17, 112, "#785338")
        + rect(1254, 590, 17, 112, "#785338")
        + rect(1110, 530, 95, 31, "#71805a")
        + rect(1126, 508, 64, 22, "#4e5148")
        + rect(1132, 514, 50, 12, "#a9c4bb")
        + rect(1007, 620, 27, 75, "#54463a")
        + rect(987, 603, 65, 20, "#615243")
        + rect(1210, 520, 42, 44, "#d8c398")
        + path("M1202 520h56v9h-56z", "#98714b")
    )
    b += (
        rect(962, 594, 47, 16, "#eee3cc")
        + rect(970, 571, 40, 20, "#8b6447")
        + rect(977, 549, 30, 20, "#5e714b")
        + rect(964, 705, 107, 65, "#dacaaa")
        + rect(968, 712, 99, 49, "#e6dac0")
        + rect(974, 721, 7, 31, "#b6a27b")
        + rect(1000, 721, 7, 31, "#b6a27b")
        + rect(1027, 721, 7, 31, "#b6a27b")
    )
    # Center seating and coffee table, with plants to soften the geometry.
    b += (
        rect(516, 608, 330, 82, "#667447")
        + rect(493, 585, 365, 48, "#7f8d54")
        + rect(532, 690, 26, 50, "#77563a")
        + rect(805, 690, 26, 50, "#77563a")
        + rect(614, 682, 200, 30, "#936843")
        + rect(634, 712, 16, 60, "#805a3b")
        + rect(780, 712, 16, 60, "#805a3b")
        + rect(663, 660, 40, 19, "#eadbb9")
        + rect(713, 650, 34, 30, "#718251")
    )
    for x, y in [
        (404, 545),
        (921, 450),
        (1320, 586),
        (433, 710),
        (880, 760),
        (1102, 292),
    ]:
        b += (
            rect(x + 20, y + 31, 7, 45, "#75543a")
            + path(f"M{x+5} {y+68}h39v8h-39z", "#855e3c")
            + path(
                f"M{x+22} {y+30}h-17v-15h11v-13h12v-15h18v11h14v18h-12v15h-26z",
                "#647b47",
            )
            + rect(x + 15, y + 5, 14, 9, "#94a960")
            + rect(x + 34, y + 16, 12, 9, "#78904c")
        )
    # warm lamps and doorway establish a lived-in, shared student home.
    b += (
        rect(708, 303, 8, 51, "#6c5038")
        + path("M678 353h66v10h-66zM690 337h42v16h-42z", "#ba9056")
        + rect(685, 362, 52, 5, "#f3d89b")
        + rect(1320, 374, 9, 161, "#805b3e")
        + rect(1330, 383, 70, 152, "#a87a4e")
        + rect(1340, 397, 48, 126, "#765538")
        + rect(1352, 426, 5, 5, "#d5b36e")
    )
    # Crisp trim foregrounds the safe crop and ties the room together.
    b += rect(0, 548, 1440, 18, "#755238") + rect(0, 566, 1440, 8, "#d0a16d")
    return svg(1440, 900, b)


def welcome_portrait():
    b = '<defs><linearGradient id="pt-sky" x2="0" y2="1"><stop stop-color="#b9cec4"/><stop offset=".72" stop-color="#e9e0c0"/><stop offset="1" stop-color="#b6bd83"/></linearGradient><pattern id="pt-floor" width="52" height="36" patternUnits="userSpaceOnUse"><path d="M0 0H52M0 0v36M26 0v36" fill="none" stroke="#936946" stroke-width="2"/><path d="M3 4h20M29 4h20" stroke="#e4bf8b" stroke-width="2"/></pattern></defs>'
    b += (
        rect(0, 0, 390, 844, "url(#pt-sky)")
        + path("M0 250Q90 199 178 239T390 218V455H0Z", "#8ea26c")
        + path("M0 310Q87 268 170 315T390 285V471H0Z", "#6f8955")
    )
    # Courtyard border greenery and pale cloud fragments.
    b += path(
        "M20 65h34v-12h45v12h28v17H20zM276 111h31v-11h44v11h20v16h-95z", "#f8efd8"
    )
    for x, y in [(0, 245), (46, 287), (342, 243), (300, 302), (16, 490), (358, 480)]:
        b += (
            rect(x + 15, y + 38, 8, 70, "#74563b")
            + path(
                f"M{x+8} {y+38}h-8v-18h11v-15h11v-13h20v11h12v17h9v19h-12v17h-37z",
                "#526e43",
            )
            + rect(x + 16, y + 4, 16, 10, "#91a65e")
        )
    # One room fills the viewport: warm walls and a large courtyard window.
    b += (
        path("M0 281L195 214l195 67v304H0Z", "#e2d0ae")
        + path("M0 281L195 214v304H0Z", "#eadbbd")
        + path("M195 214l195 67v304H195Z", "#d3bb96")
        + rect(0, 274, 390, 12, "#80603f")
        + rect(0, 286, 390, 6, "#b18a58")
        + rect(0, 510, 390, 12, "#80603f")
    )
    b += (
        rect(116, 294, 158, 126, "#72543a")
        + rect(124, 302, 142, 111, "#a9c6bd")
        + path("M124 363q44-39 73-4t69-6v60H124z", "#748d50")
        + path("M124 384q35-27 71 0t71-5v34H124z", "#607a49")
        + rect(190, 302, 7, 111, "#79583b")
        + rect(124, 360, 142, 7, "#79583b")
    )
    # Peg shelf and chore board on the back wall.
    b += (
        rect(14, 341, 84, 7, "#805a3b")
        + rect(20, 315, 25, 24, "#70804f")
        + rect(50, 321, 18, 18, "#d4bd8d")
        + rect(74, 317, 17, 22, "#8d6445")
        + rect(294, 320, 72, 97, "#79583c")
        + rect(301, 327, 58, 82, "#f1e2c2")
    )
    for y in (343, 363, 383):
        b += (
            rect(309, y, 6, 6, "#58783d")
            + path(f"M310 {y+3}l3 3 6-8 3 3-9 11-6-6z", "#58783d")
            + rect(328, y + 2, 24, 3, "#a88f62")
        )
    # Left bunk and right bookshelf, framed with tall plants.
    b += (
        rect(9, 362, 94, 197, "#6c4e34")
        + rect(17, 373, 78, 63, "#ece1c6")
        + rect(20, 377, 34, 21, "#a9aa8c")
        + rect(17, 443, 78, 70, "#e9ddc3")
        + rect(18, 500, 76, 22, "#a8794e")
        + rect(9, 353, 8, 212, "#785537")
        + rect(94, 353, 8, 212, "#785537")
    )
    b += rect(291, 429, 77, 109, "#74543a") + rect(298, 436, 63, 95, "#c3a878")
    for x, y, c in [
        (305, 442, "#728150"),
        (320, 442, "#a27c4e"),
        (339, 442, "#d4c19d"),
        (305, 474, "#a27c4e"),
        (322, 474, "#6f8152"),
        (340, 474, "#b78653"),
        (306, 507, "#dfcfaa"),
        (325, 507, "#87613f"),
        (343, 507, "#718252"),
    ]:
        b += rect(x, y, 12, 25, c)
    # Ground plane with a central rug and furniture in a legible composition.
    b += (
        rect(0, 518, 390, 326, "#bc8b61")
        + rect(0, 524, 390, 320, "url(#pt-floor)")
        + path("M52 654h277l48 143H13z", "#7e754b")
        + path("M66 661h249l36 126H37z", "#d6c596")
        + path("M79 671h222l27 104H61z", "#b7ad7e")
    )
    b += (
        rect(122, 570, 145, 14, "#835d3d")
        + rect(136, 584, 10, 80, "#76543a")
        + rect(247, 584, 10, 80, "#76543a")
        + rect(153, 549, 83, 22, "#746847")
        + rect(166, 537, 62, 12, "#bf965e")
        + rect(178, 516, 36, 20, "#4f5546")
        + rect(184, 520, 25, 11, "#9ebbb3")
    )
    b += (
        rect(160, 668, 125, 23, "#936844")
        + rect(171, 691, 10, 47, "#785439")
        + rect(264, 691, 10, 47, "#785439")
        + rect(183, 647, 32, 17, "#eadcbc")
        + rect(222, 640, 28, 25, "#718350")
    )
    # Foreground greenery, small wash basket and study lamp.
    for x, y in [(24, 578), (323, 568), (63, 730), (304, 718)]:
        b += (
            rect(x + 13, y + 22, 5, 34, "#75553b")
            + path(f"M{x+4} {y+55}h25v6H{x+4}z", "#8d6540")
            + path(f"M{x+16} {y+21}h-12v-11h8v-15h15v8h10v12h-8v11h-13z", "#5c7646")
            + rect(x + 9, y + 1, 12, 8, "#91a75a")
        )
    b += (
        rect(283, 634, 37, 37, "#e3d5b8")
        + rect(280, 629, 43, 8, "#9a7b50")
        + rect(291, 641, 4, 26, "#ad9871")
        + rect(306, 641, 4, 26, "#ad9871")
        + rect(335, 516, 4, 42, "#6e5039")
        + path("M323 514h29v8h-29zM328 501h19v13h-19z", "#bd955c")
        + rect(327, 522, 21, 4, "#f1d794")
    )
    b += rect(0, 511, 390, 10, "#76543a") + rect(0, 521, 390, 5, "#d0a16d")
    return svg(390, 844, b)


OUT.joinpath("welcome-landscape.svg").write_text(welcome_landscape())
OUT.joinpath("welcome-portrait.svg").write_text(welcome_portrait())
OUT.joinpath("resident-access.svg").write_text(
    svg(
        48,
        48,
        path("M24 3a8 8 0 1 0 0 16 8 8 0 0 0 0-16z", "#493426")
        + path("M8 43v-7c0-7 7-12 16-12s16 5 16 12v7H8z", "#58783d")
        + path("M15 34h4v9h-4zM29 34h4v9h-4zM21 28h6v4h-6z", "#f3e5c5")
        + rect(21, 39, 6, 4, "#f3e5c5"),
    )
)
icons = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
<symbol id="home" viewBox="0 0 24 24"><path d="m3 10 9-7 9 7v10h-6v-6H9v6H3z"/><path d="M10 20v-6h4v6"/></symbol>
<symbol id="chores" viewBox="0 0 24 24"><path d="M5 3h14v18H5zM8 7h2m3 0h3M8 12h2m3 0h3M8 17h2m3 0h3"/></symbol>
<symbol id="availability" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18m-13 4 2 2 4-4"/></symbol>
<symbol id="assignments" viewBox="0 0 24 24"><path d="M7 4h14v17H7zM3 8h2m-2 5h2m-2 5h2m6-9h6m-6 5h6"/></symbol>
<symbol id="delegations" viewBox="0 0 24 24"><circle cx="9" cy="8" r="4"/><path d="M2 21v-2a7 7 0 0 1 12-5m2-2h6m-3-3 3 3-3 3m-1 1v7m-4-4 4-3 4 3"/></symbol>
<symbol id="statistics" viewBox="0 0 24 24"><path d="M3 20h18M5 17v-5h4v5m3 0V7h4v10m3 0V3h3v14"/></symbol>
<symbol id="rules" viewBox="0 0 24 24"><path d="M5 3h10l4 4v14H5zM15 3v5h4m-10 4h6m-6 4h6"/></symbol>
<symbol id="menu" viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></symbol>
<symbol id="profile" viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></symbol>
<symbol id="settings" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="m19.4 15 .1.1 1.4 1.1-1.4 2.4-1.7-.7a8 8 0 0 1-1.8 1l-.3 1.8h-2.8l-.3-1.8a8 8 0 0 1-1.8-1l-1.7.7-1.4-2.4 1.4-1.1a7 7 0 0 1 0-2l-1.4-1.1 1.4-2.4 1.7.7a8 8 0 0 1 1.8-1l.3-1.8h2.8l.3 1.8a8 8 0 0 1 1.8 1l1.7-.7 1.4 2.4-1.4 1.1a7 7 0 0 1 0 2z"/></symbol>
<symbol id="chevron-left" viewBox="0 0 24 24"><path d="m15 4-8 8 8 8"/></symbol>
<symbol id="chevron-right" viewBox="0 0 24 24"><path d="m9 4 8 8-8 8"/></symbol>
<symbol id="chevron-up" viewBox="0 0 24 24"><path d="m4 15 8-8 8 8"/></symbol>
<symbol id="chevron-down" viewBox="0 0 24 24"><path d="m4 9 8 8 8-8"/></symbol>
<symbol id="close" viewBox="0 0 24 24"><path d="m5 5 14 14M19 5 5 19"/></symbol>
<symbol id="calendar" viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18"/></symbol>
<symbol id="workload" viewBox="0 0 24 24"><path d="M4 19h16M6 16V9h4v7m4 0V5h4v11"/></symbol>
<symbol id="completed" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 6-7"/></symbol>
<symbol id="cleaning" viewBox="0 0 24 24"><path d="m6 3 3 2-2 3-3-2zM8 8l9 9m-3 3 5-5m-9 5 8-8"/></symbol>
<symbol id="dishes" viewBox="0 0 24 24"><path d="M4 12h16a8 8 0 0 1-16 0zm2 0a6 6 0 0 1 12 0M12 3v3"/></symbol>
<symbol id="bathroom" viewBox="0 0 24 24"><path d="M4 12h16v3a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zm3 8v2m10-2v2M8 8V5a3 3 0 0 1 6 0"/></symbol>
<symbol id="laundry" viewBox="0 0 24 24"><path d="M5 3h14v18H5zM8 7h8m-4 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8z"/></symbol>
</svg>"""
OUT.joinpath("ui-icons.svg").write_text(icons)
OUT.joinpath("house.svg").write_text(
    svg(
        32,
        32,
        path("M14 2h4v4h4v4h4v4h4v5h-4v11H6V19H2v-5h4v-4h4V6h4z", "#58783d")
        + path("M14 9h4v4h4v5h1v9H9v-9h1v-5h4z", "#f1dfad")
        + rect(15, 20, 5, 7, "#8c703b")
        + rect(10, 19, 3, 4, "#a29a4f"),
    )
)
