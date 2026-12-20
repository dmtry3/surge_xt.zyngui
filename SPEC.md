# Widget for Surge XT: specification

- **Plugin**: Surge XT `<https://surge-synthesizer.github.io/lv2/surge-xt>` (Instrument / Hybrid Synthesizer)
- **Widget**: `zynthian_widget_surge_xt` · UI URI `http://zynthian.org/plugins/zyngui/user/surge_xt#surge_xt` · user widget (`lv2-widgets`)
- **Bundle**: `surge_xt.zyngui.lv2`
- **Repository**: `https://github.com/dmtry3/surge_xt.zyngui`
- **License**: GPL-3.0-or-later
- **Catalog package**: `Widgets/Surge XT UI` (zynthian-packages PR: pending)

## Data available (output control ports)

Surge XT exposes no LV2 output control ports for widget telemetry. The widget visualizes and edits Surge XT's input control parameters directly via `ZynthianTouchWidget`, with dynamic algorithm-aware parameter labels for oscillators and FX.

## Widget design

- **Base class**: `zyngui.zynthian_widget_touch.ZynthianTouchWidget` (full-height, `MULTI_INSTANCE = True`).
- **Palette**: Signature Surge XT studio-dark slate palette with Surge Orange (`#ff9000`, Scene A) and Electric Blue (`#38bdf8`, Scene B) accents, beveled cards, LCD value readouts, ticked grooves, metallic fader caps, and LED toggles.
- **Top-level sections** (8 custom + scene-filtered `More` fallback):
  - **Macro**: Macros 1–8, Pitch/Glide/Pitch-Bend, Drift, and VCA controls.
  - **Osc**: Oscillators 1–3 with interactive oscillator-type selector (12 algorithms), live waveform preview, and dynamic parameter labels per algorithm.
  - **Flt**: Dual filters (F1/F2) with interactive frequency-response curve, 34-type filter stepper, routing, waveshaper, feedback, and highpass.
  - **Env**: Amp & Filter ADSR envelopes with shaded curve preview and slope controls.
  - **LFO**: 6 voice LFOs with waveform selector, rate/depth/deform, and LFO envelope controls.
  - **SLFO**: 6 scene LFOs with waveform selector, rate/depth/deform, and LFO envelope controls.
  - **FX**: Multi-slot FX rack with 29-type FX selector and dynamic parameter labels per effect algorithm.
  - **Mix**: Vertical channel faders for Osc 1–3 & Noise, Ring/FM, FX Sends/Returns, and Scene/Master levels.
  - **More**: Scene-filtered 4-encoder fallback pages for all remaining Surge XT parameters (excludes inactive-scene duplicates and already-covered controls).
- **Header toggles**:
  - `SCN A / B`: switches active scene (A = orange, B = blue) and refreshes scene-bound controls.
  - `ECO / ECO+`: 3-state CPU tamer (`Off -> ECO -> ECO+ -> Off`), capping polyphony/unison voices (and bypassing internal FX in `ECO+`) and restoring original values when disabled.
- **Navigation**:
  - `Short UP / DOWN`: steps through every subpage across sections without wrapping.
  - `Bold UP / DOWN` or `ALT + LEFT / RIGHT`: jumps between top-level sections.
  - `Short SELECT + Encoder 4`: direct page selection.
  - `LEFT / RIGHT` (ALT off): untouched for chain navigation.
- **Lifecycle**: Restores original `ctrl_screens_dict` cleanly when *Custom GUI Widget* is disabled; zero idle canvas redraws when values are unchanged.

## Help page

`surge_xt.zyngui.lv2/zynthian_widget_surge_xt.html` — plain HTML fragment documenting navigation, all 8 sections + `More`, and the `SCN A/B` and `ECO/ECO+` header toggles.

## Open questions / release checklist

- [ ] Capture fresh 800×480 screenshot on Zynthian (`zyn_device.sh shot` → `zyn_device.sh package . <png>`) into `package/Art/zui_control_widget_surge_xt.png`.
- [ ] Push repository to `https://github.com/dmtry3/surge_xt.zyngui` and tag `v0.1.0`.
- [ ] Run `tools/package_pr.py v0.1.0 --dry-run` and submit PR to `zynthian/zynthian-packages` (`Widgets/Surge XT UI`).
