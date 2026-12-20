# Surge XT UI

Touch workstation widget for the **Surge XT** LV2 synthesizer (`https://surge-synthesizer.github.io/lv2/surge-xt`): a `zyngui:widget` extension bundle (`surge_xt.zyngui.lv2`), installed in `/zynthian/zynthian-plugins/lv2-widgets`.

## Highlights
- **8 custom sections** (`Macro`, `Osc`, `Flt`, `Env`, `LFO`, `SLFO`, `FX`, `Mix`) with real 4-encoder subpages and Surge XT studio-dark styling.
- **Scene A / B switching**: top-right `SCN A / B` toggle switches between Scene A (Surge Orange) and Scene B (Electric Blue), filtering inactive-scene duplicates out of `More`.
- **Dynamic algorithm-aware labels**: oscillator parameters (12 algorithms) and FX slot parameters (29 effects) automatically display the active algorithm's parameter names.
- **Visual touch controls**: live oscillator waveform preview, interactive dual-filter frequency response curve, shaded ADSR envelope preview, LFO waveform icons, and vertical mixer faders.
- **3-state `ECO / ECO+` CPU tamer**: caps polyphony/unison (and bypasses internal FX in `ECO+`) on Raspberry Pi, cleanly restoring original values when toggled off.
- **Full Zynthianic navigation**:
  - `Short UP / DOWN` steps through all subpages across sections.
  - `Bold UP / DOWN` and `ALT + LEFT / RIGHT` jump between top-level sections.
  - `Short SELECT + Encoder 4` browses and selects any page directly.
  - `LEFT / RIGHT` (ALT off) stays untouched for chain navigation.

## Installation
Install **Surge XT UI** from Zynthian Webconf (*Packages → Widgets*), or copy `surge_xt.zyngui.lv2` into `/zynthian/zynthian-plugins/lv2-widgets/` and touch `/zynthian/config/lv2.stamp`.

## Testing
```bash
ZYNTHIAN_UI_DIR=/home/demetry/projects/zynthian-ui python3 -m unittest discover -s tests -v
```

## Publishing a release
```bash
git tag v0.1.0 && git push --tags
python3 tools/package_pr.py v0.1.0 --dry-run
```

## License
GPL-3.0-or-later. See [LICENSE](LICENSE).
