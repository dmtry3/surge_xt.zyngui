"""Headless tests for surge_xt.zyngui.lv2 using zynthian-ui's zynthian_widget_touch."""

import importlib.util
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "surge_xt.zyngui.lv2"
ZYNTHIAN_UI_DIR = Path(
    os.environ.get("ZYNTHIAN_UI_DIR", str(ROOT.parent / "zynthian-ui"))
)


def _load_modules():
    spec_t = importlib.util.spec_from_file_location(
        "zynthian_ui_test_touch", ZYNTHIAN_UI_DIR / "tests" / "test_widget_touch.py"
    )
    tmod = importlib.util.module_from_spec(spec_t)
    spec_t.loader.exec_module(tmod)
    tmod._install_fake_tk_and_base()

    spec_s = importlib.util.spec_from_file_location(
        "zynthian_widget_surge_xt", BUNDLE / "zynthian_widget_surge_xt.py"
    )
    smod = importlib.util.module_from_spec(spec_s)
    sys.modules["zynthian_widget_surge_xt"] = smod
    spec_s.loader.exec_module(smod)
    return tmod, smod


def _make_surge_processor(tmod):
    cdict = {}

    def add(sym, **kw):
        cdict[sym] = tmod.FakeZCtrl(sym, **kw)

    for m in range(1, 9):
        add(f"macro_{m}", value=0.5)
    add("volume", value=0.8)
    add("polyphony_limit", value=16, vmin=1, vmax=64, default=16, is_integer=True)
    add("fx_bypass", value=0, vmin=0, vmax=3, default=0, is_integer=True)

    for sc in ("a", "b"):
        add(f"{sc}_volume", value=0.8)
        add(f"{sc}_pan", value=0.5)
        add(f"{sc}_pan2", value=0.5)
        add(f"{sc}_pitch", value=0.5)
        add(f"{sc}_portamento", value=0.0)
        add(f"{sc}_drift", value=0.1)
        add(f"{sc}_filter1_type", value=1, vmin=0, vmax=33, default=1, is_integer=True)
        add(f"{sc}_filter1_cutoff", value=0.6)
        add(f"{sc}_filter1_resonance", value=0.2)
        add(f"{sc}_filter2_type", value=0, vmin=0, vmax=33, default=0, is_integer=True)
        add(f"{sc}_filter2_cutoff", value=0.7)
        add(f"{sc}_filter2_resonance", value=0.1)
        for oi in (1, 2, 3):
            add(f"{sc}_osc{oi}_type", value=0, vmin=0, vmax=11, default=0, is_integer=True,
                labels=[f"Osc{k}" for k in range(12)], ticks=list(range(12)))
            add(f"{sc}_osc{oi}_pitch", value=0.5)
            add(f"{sc}_osc{oi}_octave", value=0.5)
            add(f"{sc}_osc{oi}_param1", value=0.5)
            add(f"{sc}_osc{oi}_param2", value=0.5)
            add(f"{sc}_osc{oi}_param6", value=0.2)
            add(f"{sc}_osc{oi}_param7", value=0.3)
            add(f"{sc}_mixer_osc{oi}_volume", value=0.8)
        for env in ("env1", "env2"):
            for st in ("attack", "decay", "sustain", "release"):
                add(f"{sc}_{env}_{st}", value=0.5)
        for li in range(1, 7):
            add(f"{sc}_lfo{li}_shape", value=0, vmin=0, vmax=9, default=0, is_integer=True)
            add(f"{sc}_lfo{li}_rate", value=0.5)
            add(f"{sc}_lfo{li}_magnitude", value=0.5)
            add(f"{sc}_slfo{li}_shape", value=0, vmin=0, vmax=9, default=0, is_integer=True)
            add(f"{sc}_slfo{li}_rate", value=0.5)
            add(f"{sc}_slfo{li}_magnitude", value=0.5)

    for slot in ("fx1", "fx2", "fx3", "fx4", "fx5", "fx6", "fx7", "fx8"):
        add(f"{slot}_type", value=1, vmin=0, vmax=28, default=0, is_integer=True)
        for p in range(4):
            add(f"{slot}_p{p}", value=0.5)

    add("extra_global_param", value=0.3)

    raw_screens = {}
    all_ctrls = list(cdict.values())
    for i in range(0, len(all_ctrls), 4):
        raw_screens[f"Raw {i // 4 + 1}"] = all_ctrls[i : i + 4]
    return tmod.FakeProcessor(cdict, raw_screens)


class SurgeXTWidgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmod, cls.smod = _load_modules()

    def _make(self):
        proc = _make_surge_processor(self.tmod)
        ctrl = self.tmod.FakeControlView(proc)
        w = self.smod.zynthian_widget_surge_xt(ctrl)
        w.width, w.height = 640, 400
        w.set_processor(proc)
        w.show()
        w.redraw()
        return proc, ctrl, w

    def test_sections_and_scene_filtering(self):
        _, _, w = self._make()
        titles = [s.title for s in w._sections]
        for expected in ("Macro", "Osc", "Flt", "Env", "LFO", "SLFO", "FX", "Mix"):
            self.assertIn(expected, titles)
        # More should exist for extra_global_param and must not include Scene B params while Scene A is active
        more = [s for s in w._sections if s.title == "More"]
        self.assertEqual(len(more), 1)
        more_syms = [z.symbol for sub in more[0].subpages for z in sub.controls]
        self.assertIn("extra_global_param", more_syms)
        self.assertFalse(any(sym.startswith("b_") for sym in more_syms))

    def test_scene_switch_and_eco_cycle(self):
        proc, _, w = self._make()
        self.assertEqual(w.scene, 0)
        w._toggle_scene()
        self.assertEqual(w.scene, 1)
        w._toggle_scene()
        self.assertEqual(w.scene, 0)

        orig_poly = proc.controllers_dict["polyphony_limit"].value
        w._toggle_eco()
        self.assertEqual(w.eco_level, 1)
        w._toggle_eco()
        self.assertEqual(w.eco_level, 2)
        w._toggle_eco()
        self.assertEqual(w.eco_level, 0)
        self.assertEqual(proc.controllers_dict["polyphony_limit"].value, orig_poly)

    def test_idle_refresh_draws_nothing(self):
        _, _, w = self._make()
        w.refresh_gui()
        before = len(w.widget_canvas.items)
        w.refresh_gui()
        self.assertEqual(len(w.widget_canvas.items), before)

    def test_osc_type_center_tap_opens_picker(self):
        import types
        _, _, w = self._make()
        w.select_section(1)  # Osc
        w.redraw()
        pick_hb = [hb for hb in w.hitboxes if hb[4] == "osc_type_pick"][0]
        w._on_press(types.SimpleNamespace(x=(pick_hb[0] + pick_hb[2]) * 0.5, y=(pick_hb[1] + pick_hb[3]) * 0.5))
        self.assertIsNotNone(w._picker)
        item2 = [hb for hb in w.hitboxes if hb[4] == "picker_item" and hb[5] == 2][0]
        w._on_press(types.SimpleNamespace(x=(item2[0] + item2[2]) * 0.5, y=(item2[1] + item2[3]) * 0.5))
        self.assertIsNone(w._picker)
        self.assertEqual(w._osc_type_idx(1), 2)

        # Press-hold-drag-release mode: press stepper, drag over item 4, release -> selects 4
        pick_hb = [hb for hb in w.hitboxes if hb[4] == "osc_type_pick"][0]
        px, py = (pick_hb[0] + pick_hb[2]) * 0.5, (pick_hb[1] + pick_hb[3]) * 0.5
        w._on_press(types.SimpleNamespace(x=px, y=py))
        self.assertIsNotNone(w._picker)
        item4 = [hb for hb in w.hitboxes if hb[4] == "picker_item" and hb[5] == 4][0]
        ix, iy = (item4[0] + item4[2]) * 0.5, (item4[1] + item4[3]) * 0.5
        w._on_drag(types.SimpleNamespace(x=ix, y=iy))
        self.assertEqual(w._picker["hover_idx"], 4)
        w._on_release(types.SimpleNamespace(x=ix, y=iy))
        self.assertIsNone(w._picker)
        self.assertEqual(w._osc_type_idx(1), 4)


if __name__ == "__main__":
    unittest.main()
