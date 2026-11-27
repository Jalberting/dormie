# Dormie UI polish progress

Updated 2026-11-23 after the P6-03 mobile bottom-sheet drag/snap checkpoint. P6-01 priorities A–D remain implemented; P6-02 remains complete. P6-03 desktop motion, mobile bottom-sheet motion and mobile horizontal resident swipe animation are implemented; remaining P6-03 responsive corrections and motion recordings are pending.

## Current checkpoint

| Part 6 item | Status | Evidence / next action |
|---|---|---|
| P6-01 visual fidelity | **Implemented and verified** | Full-scene welcome art, local SVG interface icons, refined carousel/panels/mobile sheet, responsive captures and regression checks. |
| P6-02 character/environment art | **Complete** | Original local SVG sprites and room scenes regenerated, integrated at existing paths, and captured at required viewports. Details and provenance in `ART_ASSETS.md`. |
| P6-03 motion | **Desktop and mobile interactions implemented; partial** | Desktop carousel/panels transition. Mobile sheet drag/snap and finger-following horizontal resident swipes work with reduced-motion support. Remaining responsive corrections and motion recordings are pending. |
| P6-04 cross-browser/device QA | Not started as a phase | Chromium used for P6-01 regression only; Firefox, WebKit and physical devices not tested. |
| P6-05 rules | Not started | Rules remain pending approval; no policies invented. |
| P6-06 accessibility | Not started in this work | No accessibility changes or screen-reader claims. |

## P6-02 — Character and Environment Artwork (2026-11-22)

P6-02 history and its original review captures are retained below. P6-01 screenshots and implementation notes follow.

### Changes

- Updated `scripts/create_assets.py` and regenerated the existing local SVG assets; no new runtime dependency or image service was used.
- Refined the four 64×142 resident sprites with more distinct hair silhouettes, face/garment pixel details and coordinated wardrobe colors. Kept the existing 4-sprite deterministic fallback, asset filenames, profile/carousel/welcome integration and transparency.
- Added shared-room visual details to the 480×290 dashboard interior: study furniture, sofa, chore board marks, laundry basket, cleaning tools and warm lamp. Moved the board to a clear wall area after screenshot inspection showed it covering the window.
- Furnished the 356×340 welcome vignette with a bunk frame, book cubbies, woven rug accents and small laundry props, using the same palette and isometric perspective.
- Added `ART_ASSETS.md` with generator, dimensions, license/provenance, intended usage, fallback mapping and capture instructions.
- No application logic, database, responsive interaction, carousel behavior or CSS was changed.

### Visual comparison

Fresh pre-change screenshots were captured and inspected at 1440×900 and 390×844 before regeneration; those baseline files are retained in `artifacts/P6-02/after/capture-before-review-refresh/`. The visual baseline was the plain original isometric vignette and sparsely furnished flat room. The new captures show richer shared-room furnishings and additional sprite identity details while retaining the reference's cream/olive/walnut pixel-art direction and full-body mobile carousel. Compared with the reference images, the artwork remains simpler and more geometric than painterly, and the welcome scene is still a compact vignette rather than a full-bleed illustrated dorm. No UI controls or text are baked into assets.

Current after captures (1440×900 desktop, 390×844 mobile):

- Welcome: `artifacts/P6-02/after/welcome-desktop.png`, `artifacts/P6-02/after/welcome-mobile.png`
- Dashboard: `artifacts/P6-02/after/desktop-closed.png`, `artifacts/P6-02/after/desktop-open.png`, `artifacts/P6-02/after/mobile-closed.png`, `artifacts/P6-02/after/mobile-open.png`

### Verification

- `python scripts/create_assets.py`: passed; all seven expected SVGs regenerated.
- Browser harness after regeneration: **12 scenario groups passed**, including target desktop/mobile sizes, both open/closed dashboard states, mobile swipe and sheet drag, responsive resize, identity isolation, and no uncaught browser errors.
- Latest regression rerun for this review package: **42 passed** in 8.97s, one non-failing Starlette/httpx deprecation warning. The existing Draft 2 Python 3.12 runner executed with the independent repository as cwd/import root.
- `node --check app/static/app.js`: passed.
- Live-app screenshot refresh: all six files saved in `artifacts/P6-02/after/` at exact viewport dimensions. Sign-in was Alex, Bea was selected for all dashboard views, and the demo week was Nov 9, 2026. No chore, rating, availability or assignment writes were made.

### P6-02 status and remaining difference

Artwork load paths and existing avatar mapping were verified by the browser workflows; generated SVG viewBoxes and crisp-edge rendering were inspected. The app remains interactive because only the existing illustration assets changed. Reference art is higher-detail painterly concept art; current original SVG pixel illustrations are clearer and more modular but do not match that rendering detail. This is documented as an art-direction limitation rather than a pixel-perfect claim.

## P6-01 — Visual Fidelity (2026-11-22)

### Implemented

- Replaced the small welcome vignette with separate locally generated portrait (`390×844`) and landscape (`1440×900`) dorm/courtyard environments. The scenes add room-scale walls, windows, bunks, shelves, study furniture, floor/rug, plants and courtyard foliage. Dormie branding, START and the upper-right resident access control remain live HTML. The resident access control uses a local pixel-art person icon and leads to sign-in/registration.
- Refined the desktop coverflow with a stronger selected/neighbor scale and perspective, greater center prominence, clearer panel headings and workload section icons. Both contextual panels remain independently scrollable and keyboard-focusable; the selected resident remains in the center lane.
- Refined mobile sheet spacing and summary hierarchy, made the selected full-body character visible above the expanded sheet, exposed a labeled return-to-my-status action in the sheet, kept the date control compact, and improved the dorm background visibility. Horizontal browsing, arrows, sheet dragging and accessible expand/collapse remain available.
- Replaced Unicode navigation and task symbols with a locally bundled SVG icon sprite. Applied consistent earthy tokens, borders, button treatments and shadows.
- Kept authentication, database, workload logic and app workflows unchanged. `scripts/browser_check.py` now checks welcome reflow at 1024, 1023 and 320 widths; responsive dashboard checks include the 1024/1023 boundary and 320px.

### Before/after comparison and evidence

- Before screenshots are preserved under `artifacts/P6-01/before/` from the latest P6-02 baseline.
- After captures are under `artifacts/P6-01/after/`: six required welcome/dashboard views at 1440×900 and 390×844, plus welcome and open-dashboard reflow captures at 1024, 1023 and 320px.
- Compared with the baseline, the welcome art now fills the viewport and shows a furnished shared room and vegetation; the upper-right resident icon is restored. Desktop panels and a deeper coverflow clarify the selected resident. Mobile status priorities are clearer, the collapsed avatar remains full-body, and the opened sheet no longer hides the whole character or overlays it with the resident identity chip.
- Remaining art gap: the new original SVGs are geometric and less painterly than the reference illustrations. A closer match would require original/licensed artwork delivered as separate text-free portrait (390×844) and landscape (1440×900) welcome backgrounds plus a dashboard dorm background (at least 1440×800); no reference mockup is embedded as UI.

### Verification

- `python3 scripts/create_assets.py`: passed; generated local scenes and icon assets.
- `/home/roi/Documents/Projects/DS187/Draft 2/.venv/bin/pytest -q`: **42 passed**, one existing Starlette/httpx deprecation warning (8.87s).
- `/home/roi/Documents/Projects/DS187/Draft 2/.venv/bin/python scripts/browser_check.py`: **12 scenario groups passed**, including 1440×900 desktop, 390×844 mobile, 1024/1023 breakpoint, 320px reflow, actual mobile swipes/sheet drags, account isolation and no uncaught browser errors.
- `node --check app/static/app.js`, Python compilation of the generator/browser harness, and `git diff --check`: passed.

P6-01 priorities A–D are implemented. The artwork remains less painterly than the supplied references. No work on P6-03 or later phases was performed.

## P6-03 — Desktop Carousel and Panel Motion (2026-11-22)

- Added 240ms eased transforms for desktop resident positions, scale and perspective, with coordinated filter/opacity transitions for adjacent characters. Selected resident changes still use the existing latest-request sequence guard; keyboard arrows, resident clicks and Escape continue to use the same controls/state.
- Added desktop panel visibility timing so opening fades/slides both panels in and closing lets opacity/position finish before hiding them. The center resident remains visible between the panels.
- Repositioned desktop carousel arrows using the panel-width-aware desktop rule, including the 1024px layout. Mobile CSS/gesture timing was not changed in this desktop-only checkpoint.
- Existing `prefers-reduced-motion: reduce` rules disable transitions; the final desktop override also explicitly keeps carousel and panel transitions off under reduced motion.
- Verification: pytest **42 passed** (8.67s; one existing Starlette/httpx deprecation warning); browser harness **12 scenario groups passed**, including rapid browsing, keyboard arrows/Escape, resize at 1024/1023 and reduced-motion; `node --check` and `git diff --check` passed.
- At that checkpoint, all mobile P6-03 motion remained pending. The later bottom-sheet work is recorded below; horizontal swipe transitions, remaining responsive corrections, repeated panel-toggle capture and motion demonstration recordings remain pending.

## P6-03 — Mobile Bottom-Sheet Drag and Snap (2026-11-23)

- Enhanced the existing sheet gesture handlers to track drag distance and velocity, constrain the live sheet height, and snap to expanded/collapsed state after a deliberate drag or quick flick. A drag below the threshold returns to the prior state. Mouse/pointer and touch paths are kept separate so touch movement is not processed twice.
- Expanded the drag start zone to the sheet’s top handle band. The scrollable content remains native and is not captured as a sheet drag; existing expand/collapse controls remain available.
- Pointer/touch cancellation clears transient height and dragging state while preserving the prior open state, allowing the sheet to return to its CSS snap height. The 280ms eased height transition runs after release; active finger tracking has no lag. `prefers-reduced-motion: reduce` disables the sheet transition.
- Verification: `node --check app/static/app.js` passed. `scripts/browser_check.py` passed all **12 scenario groups**, including real mobile touch drags up/down, sheet scrolling without collapse, accessible expand/collapse controls, cancellation recovery, reduced motion, 1024/1023 breakpoint and 320px reflow.
- At this checkpoint, horizontal resident swipe animation was still pending. It is recorded in the subsequent section; remaining P6-03 work is responsive corrections, repeated panel-toggle-specific capture, and desktop/mobile motion recordings.

## P6-03 — Mobile Horizontal Resident Swipe (2026-11-23)

- The mobile carousel now tracks horizontal touch movement with the selected resident following the finger and the adjacent resident entering from the swipe direction. Releasing beyond the distance/velocity threshold transitions to the next or previous resident; a shorter swipe eases back to the original position.
- The gesture locks to horizontal only after a clear direction is established. Vertical movement remains available to native scrolling, and the bottom-sheet drag continues to use its separate top-handle region and touch handlers. Cancelled carousel gestures settle back safely.
- Overlapping swipes are queued during the settle transition. Existing arrow and keyboard navigation still use the same resident browsing state; reduced motion removes the settle animation and shortens the transition wait. The signed-in resident remains `state.me`; browsing updates only the viewed resident.
- Verification: `node --check app/static/app.js` passed. The browser harness passed all **12 scenario groups**. An augmented temporary mobile scenario also passed: sub-threshold swipe snapback, two quick consecutive swipes, arrow navigation afterward, authenticated account identity, bottom-sheet gestures and native sheet scrolling. The temporary assertions were removed after the run.
- Remaining P6-03 work: outstanding responsive corrections, repeated panel-toggle-specific capture, and desktop/mobile motion recordings. No desktop animation or other improvement phase was changed.

## Limitations

The artwork remains an original, simpler geometric SVG interpretation of the more painterly references. Firefox, WebKit, physical devices, assistive technology and formal contrast measurements were not part of P6-01. No database or workload logic was changed. Prior screenshot sets were preserved under `artifacts/P6-02/after/capture-*`.
