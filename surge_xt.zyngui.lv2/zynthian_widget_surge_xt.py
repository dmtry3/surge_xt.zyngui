# ******************************************************************************
# ZYNTHIAN PROJECT: Zynthian GUI
#
# Surge XT Touch Widget built on zyngui.zynthian_widget_touch.ZynthianTouchWidget
#
# Copyright (C) 2026 dmtry3 / Zynthian Contributors
#
# ******************************************************************************

"""Surge XT LV2 widget built on Zynthian's ZynthianTouchWidget base class.

Features:
- Signature Surge XT studio-dark slate palette with Surge Orange (Scene A)
  and Electric Blue (Scene B) accents
- Custom Surge XT-styled controls (beveled cards, LCD value readouts,
  ticked grooves, metallic slider/fader caps, LED toggles) applied across
  all custom tabs and More fallback pages
- 8 top-level sections: Macro, Osc, Flt, Env, LFO, SLFO, FX, Mix + More
- Smart scene filtering so inactive-scene duplicates never clutter More
- Large touch-friendly header tabs (56 px) and recessed sub-bars (48 px)
"""

import math
import re

from zyngui.zynthian_widget_touch import (
    TouchSection,
    TouchSubpage,
    ZynthianTouchWidget,
    format_zctrl_value,
    mix_hex,
    set_zctrl_norm,
    zctrl_norm,
)

MULTI_INSTANCE = True

SURGE_ORANGE = "#ff9000"
SURGE_ORANGE_HI = "#ffb347"
SURGE_BLUE = "#38bdf8"
SURGE_BLUE_HI = "#7dd3fc"
SURGE_TEAL = "#2dd4bf"

OSC_TYPES = [
    "Classic", "Modern", "Wavetable", "Window", "Sine", "FM2",
    "FM3", "String", "Twist", "Alias", "S&H Noise", "Audio In",
]

OSC_PARAM_NAMES = {
    0:  ["Shape", "Width 1", "Width 2", "Sub Mix", "Sync", "Detune", "Voices"],
    1:  ["Saw", "Pulse", "Tri/Sub", "Width", "Sync", "Detune", "Voices"],
    2:  ["Morph", "Skew V", "Saturate", "Formant", "Skew H", "Detune", "Voices"],
    3:  ["Morph", "Formant", "Window", "Low Cut", "High Cut", "Detune", "Voices"],
    4:  ["Shape", "Feedback", "FM Mode", "Low Cut", "High Cut", "Detune", "Voices"],
    5:  ["M1 Amt", "M1 Ratio", "M2 Amt", "M2 Ratio", "M12 Off", "Phase", "Feedback"],
    6:  ["M1 Amt", "M1 Ratio", "M2 Amt", "M2 Ratio", "M3 Amt", "M3 Ratio", "Feedbk"],
    7:  ["Exciter", "S1 Decay", "S2 Decay", "Detune", "Balance", "Stiff", "Tone"],
    8:  ["Engine", "Harmonic", "Timbre", "Morph", "Aux Mix", "LPG Rsp", "LPG Dec"],
    9:  ["Wave", "Wrap", "Mask", "Thresh", "Crush", "Detune", "Voices"],
    10: ["Correl", "Width", "Low Cut", "High Cut", "Sync", "Detune", "Voices"],
    11: ["Channel", "Gain", "Scn Mix", "Low Cut", "High Cut", "Param 6", "Param 7"],
}

FILTER_TYPES = [
    "Off", "LP 12dB", "LP 24dB", "LP Ladder", "HP 12dB", "HP 24dB",
    "BP 12dB", "Notch 12", "Comb +", "S&H", "Vintage", "OB-Xd 12",
    "OB-Xd 24", "K35 LP", "K35 HP", "Diode Lad", "CutWrp LP", "CutWrp HP",
    "CutWrp N", "CutWrp BP", "OB-Xd HP", "OB-Xd N", "OB-Xd BP", "BP 24dB",
    "Notch 24", "Comb -", "Allpass", "CutWrp AP", "ResWrp LP", "ResWrp HP",
    "ResWrp N", "ResWrp BP", "ResWrp AP", "Tri-Pole",
]

FX_TYPES = [
    "Off", "Delay", "Reverb 1", "Phaser", "Rotary", "Distortion",
    "EQ", "FreqShift", "Conditioner", "Chorus", "Vocoder", "Reverb 2",
    "Flanger", "RingMod", "Airwindows", "Neuron", "Graphic EQ", "Resonator",
    "CHOW", "Exciter", "Ensemble", "Combulator", "Nimbus", "Tape",
    "Treemonster", "Waveshaper", "Mid-Side", "Spring Rev", "Bonsai",
]

FX_PARAM_NAMES = {
    0:  ["Param 1", "Param 2", "Param 3", "Param 4", "Param 5", "Param 6", "Param 7", "Param 8", "Param 9", "Param 10", "Param 11", "Param 12"],
    1:  ["Left Time", "Right Time", "Feedback", "Crossfeed", "Low Cut", "High Cut", "Mod Rate", "Mod Depth", "Ducking", "Width", "Mix", "—"],
    2:  ["Pre-Delay", "Shape", "Room Size", "Decay", "Damping", "Low Cut", "Freq 1", "Gain 1", "High Cut", "Mix", "Width", "—"],
    3:  ["Stages", "Spread", "Center", "Sharpness", "Mod Rate", "Mod Depth", "Stereo", "Feedback", "Tone", "Mix", "Width", "—"],
    4:  ["Horn Rate", "Doppler", "Tremolo", "Rotor Rate", "Drive", "Model", "Width", "Mix", "—", "—", "—", "—"],
    5:  ["Pre Gain", "Pre Freq", "Pre BW", "Pre HiCut", "Drive", "Feedback", "Post Gain", "Post Freq", "Post BW", "Post HiCut", "Model", "—"],
    6:  ["B1 Gain", "B1 Freq", "B1 BW", "B2 Gain", "B2 Freq", "B2 BW", "B3 Gain", "B3 Freq", "B3 BW", "Gain", "—", "—"],
    7:  ["Left Shift", "Right Shift", "Delay", "Feedback", "Mix", "—", "—", "—", "—", "—", "—", "—"],
    8:  ["Bass", "Treble", "Width", "Balance", "Threshold", "Attack", "Release", "Gain", "—", "—", "—", "—"],
    9:  ["Rate", "Depth", "Time", "Feedback", "Low Cut", "High Cut", "Mix", "Width", "—", "—", "—", "—"],
    10: ["Gain", "Gate", "Rate", "Unvoiced", "Quality", "Bands", "Min Freq", "Max Freq", "Mod Exp", "Mod Ctr", "Mix", "—"],
    11: ["Pre-Delay", "Room Size", "Decay", "Diffusion", "Buildup", "Mod", "LF Damp", "HF Damp", "Width", "Mix", "—", "—"],
    12: ["Mode", "Wave", "Rate", "Depth", "Voices", "Spacing", "Pitch", "Feedback", "FB Damp", "Width", "Mix", "—"],
    13: ["Carrier", "Freq", "Unison", "Detune", "Diode Fwd", "Diode Lin", "Low Cut", "High Cut", "Mix", "—", "—", "—"],
    14: ["Type", "Param 1", "Param 2", "Param 3", "Param 4", "Param 5", "Param 6", "Param 7", "Param 8", "Param 9", "Param 10", "—"],
    15: ["Drive", "Squash", "Bias", "LFO Wave", "LFO Rate", "LFO Depth", "Width", "Gain", "Mix", "—", "—", "—"],
    16: ["30 Hz", "60 Hz", "120 Hz", "250 Hz", "500 Hz", "1 kHz", "2 kHz", "4 kHz", "8 kHz", "16 kHz", "Gain", "—"],
    17: ["Mode", "B1 Freq", "B1 Res", "B1 Gain", "B2 Freq", "B2 Res", "B2 Gain", "B3 Freq", "B3 Res", "B3 Gain", "Gain", "Mix"],
    18: ["Threshold", "Ratio", "Mix", "—", "—", "—", "—", "—", "—", "—", "—", "—"],
    19: ["Drive", "Freq", "Tone", "Atten", "Mix", "—", "—", "—", "—", "—", "—", "—"],
    20: ["BBD Type", "LFO1 Freq", "LFO1 Dpth", "LFO2 Freq", "LFO2 Dpth", "Clock", "Sat", "Gain", "Mix", "Width", "—", "—"],
    21: ["Noise", "Center", "Offset 1", "Offset 2", "Feedback", "Tone", "Pan 2", "Pan 3", "Mix", "—", "—", "—"],
    22: ["Mode", "Position", "Size", "Pitch", "Density", "Texture", "Spread", "Feedback", "Reverb", "Freeze", "Mix", "Quality"],
    23: ["Drive", "Sat", "Bias", "Tone", "Speed", "Gap", "Spacing", "Hyst", "Wow", "Flutter", "Mix", "—"],
    24: ["Threshold", "Speed", "HPF", "LPF", "Pitch", "Ring Mix", "Width", "Mix", "—", "—", "—", "—"],
    25: ["Shape", "Drive", "Bias", "Low Cut", "High Cut", "Gain", "Mix", "—", "—", "—", "—", "—"],
    26: ["Matrix", "M Gain", "S Gain", "M HP", "M LP", "S HP", "S LP", "Width", "Mix", "—", "—", "—"],
    27: ["Decay", "Refl", "Spin", "Damp", "Mix", "Width", "—", "—", "—", "—", "—", "—"],
    28: ["Bass Bst", "Sat", "Dull", "Bias", "Noise", "Sens", "Gain", "Mix", "—", "—", "—", "—"],
}

LFO_SHAPES = [
    "Sine", "Tri", "Square", "Saw", "Noise",
    "S&H", "Env", "Step", "MSEG", "Formula",
]
LFO_WAVE_KINDS = ("sine", "tri", "square", "saw_up", "sh", "sh", "tri", "square")


def _norm_key(text):
    return re.sub(r"[^a-z0-9]+", "", str(text or "").lower())


def _enum_idx(zctrl, count):
    if zctrl is None or count <= 1:
        return 0
    if hasattr(zctrl, "get_value2index"):
        try:
            idx = zctrl.get_value2index()
            if idx is not None:
                return max(0, min(count - 1, int(idx)))
        except Exception:
            pass
    return max(0, min(count - 1, int(round(zctrl_norm(zctrl) * (count - 1)))))


def _set_enum_idx(zctrl, idx, count):
    if zctrl is None or count <= 1:
        return
    idx = max(0, min(count - 1, int(idx)))
    ticks = getattr(zctrl, "ticks", None)
    if ticks and idx < len(ticks):
        try:
            zctrl.set_value(ticks[idx], send=True)
            return
        except Exception:
            pass
    set_zctrl_norm(zctrl, idx / float(count - 1))


def _fmt_surge_cutoff(zctrl):
    n = zctrl_norm(zctrl)
    hz = 13.75 * (2.0 ** (n * 10.2))
    if hz >= 1000.0:
        return f"{hz / 1000.0:.2f}k" if hz < 10000.0 else f"{hz / 1000.0:.1f}k"
    return f"{int(round(hz))}Hz"


def _fmt_pct(zctrl):
    return f"{int(round(zctrl_norm(zctrl) * 100))}%"


def _fmt_bipolar_pct(zctrl):
    v = int(round((zctrl_norm(zctrl) - 0.5) * 200))
    return f"{v:+d}%" if v != 0 else "0%"


def _fmt_octave(zctrl):
    octv = int(round(zctrl_norm(zctrl) * 6)) - 3
    return f"{octv:+d} oct" if octv != 0 else "0 oct"


def _fmt_semitones(zctrl):
    st = (zctrl_norm(zctrl) - 0.5) * 24.0
    if abs(st) < 0.05:
        return "0.0 st"
    return f"{st:+.1f} st"


def _fmt_voices(zctrl):
    v = max(1, min(16, int(round(1 + zctrl_norm(zctrl) * 15))))
    return f"{v} v"


def _fmt_sync(zctrl):
    st = zctrl_norm(zctrl) * 60.0
    return f"+{st:.1f} st" if st >= 0.05 else "Off"


def _filter_curve_mode(type_name):
    t = str(type_name or "").upper()
    if "HP" in t:
        return "hp"
    if "BP" in t:
        return "bp"
    if "NOTCH" in t or t.endswith(" N"):
        return "notch"
    return "lp"


class zynthian_widget_surge_xt(ZynthianTouchWidget):
    """Surge XT Hybrid Synth widget built on ZynthianTouchWidget."""

    def __init__(self, parent):
        super().__init__(parent)
        self.scene = 0  # 0 = Scene A (orange), 1 = Scene B (blue)
        self.osc_idx = 0
        self.lfo_idx = 0
        self.slfo_idx = 0
        self.fx_slot_idx = 0
        self.eco_level = 0  # 0 = Off, 1 = ECO, 2 = ECO+
        self._eco_backup = {}
        self._ctrl_by_sym = {}
        self._ctrl_by_norm = {}
        self._apply_surge_palette()

    def _apply_surge_palette(self):
        accent = SURGE_BLUE if self.scene == 1 else SURGE_ORANGE
        accent_hi = SURGE_BLUE_HI if self.scene == 1 else SURGE_ORANGE_HI
        self.pal = {
            "bg": "#1c2026",
            "panel": "#2c323b",
            "panel_hi": "#3a424d",
            "bevel": "#49525f",
            "lcd": "#0e1116",
            "border": "#444d59",
            "border_hi": "#687485",
            "cap": "#414a56",
            "cap_hi": "#9da8b8",
            "grid": "#232830",
            "track": "#161a20",
            "accent": accent,
            "accent_hi": accent_hi,
            "signal": SURGE_TEAL,
            "amber": SURGE_ORANGE_HI,
            "text": "#f2f5f8",
            "text_sub": "#c2cbd6",
            "dim": "#8591a1",
            "warn": SURGE_ORANGE,
            "error": "#f05a5a",
        }
        try:
            self.widget_canvas.configure(bg=self.pal["bg"])
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Controller Resolution & Declarative Section Map
    # ------------------------------------------------------------------

    def _scene_prefix(self):
        return "a" if self.scene == 0 else "b"

    def _fx_slots(self):
        """All 12 FX slots for current scene: Insert 1-4, Send 1-4, Global 1-4."""
        if self.scene == 0:
            return [
                ("I1", "fx1"), ("I2", "fx2"), ("I3", "fx9"), ("I4", "fx10"),
                ("S1", "fx5"), ("S2", "fx6"), ("S3", "fx13"), ("S4", "fx14"),
                ("G1", "fx7"), ("G2", "fx8"), ("G3", "fx15"), ("G4", "fx16"),
            ]
        return [
            ("I1", "fx3"), ("I2", "fx4"), ("I3", "fx11"), ("I4", "fx12"),
            ("S1", "fx5"), ("S2", "fx6"), ("S3", "fx13"), ("S4", "fx14"),
            ("G1", "fx7"), ("G2", "fx8"), ("G3", "fx15"), ("G4", "fx16"),
        ]

    def _index_controllers(self):
        self._ctrl_by_sym = {}
        self._ctrl_by_norm = {}
        if not self.processor:
            return
        cdict = getattr(self.processor, "controllers_dict", None) or {}
        for sym, z in cdict.items():
            if z is None:
                continue
            self._ctrl_by_sym[sym] = z
            self._ctrl_by_norm[_norm_key(sym)] = z
            for attr in ("symbol", "name", "short_name"):
                v = getattr(z, attr, None)
                if v:
                    self._ctrl_by_norm.setdefault(_norm_key(v), z)

    def _get_zctrl(self, raw_key):
        key = raw_key.replace("{s}", self._scene_prefix())
        for cand in ("surge_xt_" + key, key):
            z = self._ctrl_by_sym.get(cand)
            if z is not None:
                return z
        for cand in ("surge_xt_" + key, key):
            z = self._ctrl_by_norm.get(_norm_key(cand))
            if z is not None:
                return z
        return None

    def _osc_type_idx(self, oi):
        return _enum_idx(self._get_zctrl(f"{{s}}_osc{oi}_type"), len(OSC_TYPES))

    def _osc_param_names(self, oi):
        return OSC_PARAM_NAMES.get(self._osc_type_idx(oi), OSC_PARAM_NAMES[0])

    def _fx_type_idx(self, fx_key):
        return _enum_idx(self._get_zctrl(f"{fx_key}_type"), len(FX_TYPES))

    def _fx_param_names(self, fx_key):
        return FX_PARAM_NAMES.get(self._fx_type_idx(fx_key), FX_PARAM_NAMES[0])

    def _sync_fx_short_names(self, fx_key, slot_lbl):
        pnames = self._fx_param_names(fx_key)
        for i in range(12):
            zp = self._get_zctrl(f"{fx_key}_p{i}")
            if zp is not None:
                pn = pnames[i] if i < len(pnames) and pnames[i] != "—" else f"P{i + 1}"
                zp.short_name = f"{slot_lbl} {pn}"

    def _resolve_items(self, items):
        sc_tag = "A" if self.scene == 0 else "B"
        ctrls = []
        for raw_key, short_lbl in items:
            z = self._get_zctrl(raw_key)
            if z is not None:
                z.short_name = f"{sc_tag}:{short_lbl}" if "{s}" in raw_key else short_lbl
                ctrls.append(z)
        return ctrls

    def _is_other_scene_ctrl(self, sym):
        """Return True if controller belongs exclusively to the inactive scene."""
        s = str(sym or "").lower()
        if s.startswith("surge_xt_"):
            s = s[9:]
        other = "b_" if self.scene == 0 else "a_"
        if s.startswith(other):
            return True
        other_fx = ("fx3_", "fx4_", "fx11_", "fx12_") if self.scene == 0 else ("fx1_", "fx2_", "fx9_", "fx10_")
        return any(s.startswith(pfx) for pfx in other_fx)

    def _build_lfo_subs(self, prefix_sec, base_idx, tag_prefix):
        subs = []
        for i in range(6):
            lkey = f"lfo{base_idx + i}"
            ltag = f"{tag_prefix}{i + 1}"
            subs.append(
                TouchSubpage(
                    title=f"{prefix_sec}: {ltag} Wave",
                    label=f"{ltag} Wave",
                    controls=self._resolve_items([
                        (f"{{s}}_{lkey}_shape", f"{ltag} Shape"),
                        (f"{{s}}_{lkey}_rate", f"{ltag} Rate"),
                        (f"{{s}}_{lkey}_magnitude", f"{ltag} Depth"),
                        (f"{{s}}_{lkey}_deform", f"{ltag} Deform"),
                    ]),
                    meta={"section": prefix_sec, "lfo_local": i, "bank": 0},
                )
            )
            subs.append(
                TouchSubpage(
                    title=f"{prefix_sec}: {ltag} Trig",
                    label=f"{ltag} Trig",
                    controls=self._resolve_items([
                        (f"{{s}}_{lkey}_phase", f"{ltag} Phase"),
                        (f"{{s}}_{lkey}_delay", f"{ltag} Delay"),
                        (f"{{s}}_{lkey}_trigmode", f"{ltag} Trig"),
                        (f"{{s}}_{lkey}_unipolar", f"{ltag} Polar"),
                    ]),
                    meta={"section": prefix_sec, "lfo_local": i, "bank": 1},
                )
            )
            subs.append(
                TouchSubpage(
                    title=f"{prefix_sec}: {ltag} Env",
                    label=f"{ltag} Env",
                    controls=self._resolve_items([
                        (f"{{s}}_{lkey}_attack", f"{ltag} Atk"),
                        (f"{{s}}_{lkey}_hold", f"{ltag} Hold"),
                        (f"{{s}}_{lkey}_decay", f"{ltag} Dec"),
                        (f"{{s}}_{lkey}_release", f"{ltag} Rel"),
                    ]),
                    meta={"section": prefix_sec, "lfo_local": i, "bank": 2},
                )
            )
        return subs

    def _build_sections(self):
        macro_subs = [
            TouchSubpage(
                title="Macro: M 1-4",
                label="M 1-4",
                controls=self._resolve_items([(f"macro_{i}", f"Macro {i + 1}") for i in range(4)]),
                meta={"section": "Macro", "bank": 0},
            ),
            TouchSubpage(
                title="Macro: M 5-8",
                label="M 5-8",
                controls=self._resolve_items([(f"macro_{i}", f"Macro {i + 1}") for i in range(4, 8)]),
                meta={"section": "Macro", "bank": 1},
            ),
            TouchSubpage(
                title="Macro: Play",
                label="Play",
                controls=self._resolve_items([
                    ("{s}_polymode", "PlayMode"),
                    ("{s}_octave", "Octave"),
                    ("{s}_pitch", "Pitch"),
                    ("{s}_portamento", "Glide"),
                ]),
                meta={"section": "Macro", "bank": 2},
            ),
            TouchSubpage(
                title="Macro: Voice",
                label="Voice",
                controls=self._resolve_items([
                    ("{s}_pbrange_up", "PB Up"),
                    ("{s}_pbrange_dn", "PB Down"),
                    ("{s}_drift", "Drift"),
                    ("{s}_vca_level", "VCA Gain"),
                ]),
                meta={"section": "Macro", "bank": 3},
            ),
            TouchSubpage(
                title="Macro: Global",
                label="Global",
                controls=self._resolve_items([
                    ("scenemode", "Scn Mode"),
                    ("splitkey", "Split Key"),
                    ("polylimit", "Poly Lim"),
                    ("character", "Character"),
                ]),
                meta={"section": "Macro", "bank": 4},
            ),
            TouchSubpage(
                title="Macro: System",
                label="System",
                controls=self._resolve_items([
                    ("{s}_vca_velsense", "Vel>VCA"),
                    ("{s}_ktrkroot", "Key Root"),
                    ("fx_bypass", "FX Byp"),
                    ("scene_active", "Act Scn"),
                ]),
                meta={"section": "Macro", "bank": 5},
            ),
        ]

        osc_subs = []
        for oi in range(1, 4):
            pnames = self._osc_param_names(oi)
            osc_subs.append(
                TouchSubpage(
                    title=f"Osc: O{oi} Shape",
                    label=f"O{oi} Shape",
                    controls=self._resolve_items([
                        (f"{{s}}_osc{oi}_type", f"O{oi} Type"),
                        (f"{{s}}_osc{oi}_param0", f"O{oi} {pnames[0]}"),
                        (f"{{s}}_osc{oi}_param1", f"O{oi} {pnames[1]}"),
                        (f"{{s}}_osc{oi}_param2", f"O{oi} {pnames[2]}"),
                    ]),
                    meta={"section": "Osc", "osc": oi - 1, "bank": 0},
                )
            )
            osc_subs.append(
                TouchSubpage(
                    title=f"Osc: O{oi} Pitch",
                    label=f"O{oi} Pitch",
                    controls=self._resolve_items([
                        (f"{{s}}_osc{oi}_octave", f"O{oi} Oct"),
                        (f"{{s}}_osc{oi}_pitch", f"O{oi} Pitch"),
                        (f"{{s}}_osc{oi}_param5", f"O{oi} {pnames[5]}"),
                        (f"{{s}}_osc{oi}_param6", f"O{oi} {pnames[6]}"),
                    ]),
                    meta={"section": "Osc", "osc": oi - 1, "bank": 1},
                )
            )
            osc_subs.append(
                TouchSubpage(
                    title=f"Osc: O{oi} Extra",
                    label=f"O{oi} Extra",
                    controls=self._resolve_items([
                        (f"{{s}}_osc{oi}_param3", f"O{oi} {pnames[3]}"),
                        (f"{{s}}_osc{oi}_param4", f"O{oi} {pnames[4]}"),
                        (f"{{s}}_osc{oi}_keytrack", f"O{oi} KeyTrk"),
                        (f"{{s}}_osc{oi}_retrigger", f"O{oi} Retrig"),
                    ]),
                    meta={"section": "Osc", "osc": oi - 1, "bank": 2},
                )
            )

        flt_subs = [
            TouchSubpage(
                title="Flt: F1",
                label="Filter 1",
                controls=self._resolve_items([
                    ("{s}_filter1_cutoff", "F1 Cutoff"),
                    ("{s}_filter1_resonance", "F1 Reso"),
                    ("{s}_filter1_envmod", "F1 EnvMod"),
                    ("{s}_filter1_keytrack", "F1 KeyTrk"),
                ]),
                meta={"section": "Flt", "bank": 0},
            ),
            TouchSubpage(
                title="Flt: F2",
                label="Filter 2",
                controls=self._resolve_items([
                    ("{s}_filter2_cutoff", "F2 Cutoff"),
                    ("{s}_filter2_resonance", "F2 Reso"),
                    ("{s}_filter2_envmod", "F2 EnvMod"),
                    ("{s}_filter2_keytrack", "F2 KeyTrk"),
                ]),
                meta={"section": "Flt", "bank": 1},
            ),
            TouchSubpage(
                title="Flt: Route",
                label="Route/WS",
                controls=self._resolve_items([
                    ("{s}_fb_config", "F Config"),
                    ("{s}_f_balance", "F Balance"),
                    ("{s}_ws_drive", "WS Drive"),
                    ("{s}_ws_type", "WS Type"),
                ]),
                meta={"section": "Flt", "bank": 2},
            ),
            TouchSubpage(
                title="Flt: HP/FB",
                label="HP / FB",
                controls=self._resolve_items([
                    ("{s}_f2_cf_is_offset", "F2 Offset"),
                    ("{s}_f2_link_resonance", "F2 Link"),
                    ("{s}_feedback", "Feedback"),
                    ("{s}_lowcut", "Highpass"),
                ]),
                meta={"section": "Flt", "bank": 3},
            ),
            TouchSubpage(
                title="Flt: Subtype",
                label="Subtype",
                controls=self._resolve_items([
                    ("{s}_filter1_subtype", "F1 Subtype"),
                    ("{s}_filter2_subtype", "F2 Subtype"),
                ]),
                meta={"section": "Flt", "bank": 4},
            ),
        ]

        env_subs = [
            TouchSubpage(
                title="Env: Amp ADSR",
                label="Amp ADSR",
                controls=self._resolve_items([
                    ("{s}_env1_attack", "Amp Atk"),
                    ("{s}_env1_decay", "Amp Dec"),
                    ("{s}_env1_sustain", "Amp Sus"),
                    ("{s}_env1_release", "Amp Rel"),
                ]),
                meta={"section": "Env", "env": 1, "bank": 0},
            ),
            TouchSubpage(
                title="Env: Amp Shape",
                label="Amp Shape",
                controls=self._resolve_items([
                    ("{s}_env1_attack_shape", "Atk Curv"),
                    ("{s}_env1_decay_shape", "Dec Curv"),
                    ("{s}_env1_release_shape", "Rel Curv"),
                    ("{s}_env1_mode", "Amp Mode"),
                ]),
                meta={"section": "Env", "env": 1, "bank": 1},
            ),
            TouchSubpage(
                title="Env: Flt ADSR",
                label="Flt ADSR",
                controls=self._resolve_items([
                    ("{s}_env2_attack", "Flt Atk"),
                    ("{s}_env2_decay", "Flt Dec"),
                    ("{s}_env2_sustain", "Flt Sus"),
                    ("{s}_env2_release", "Flt Rel"),
                ]),
                meta={"section": "Env", "env": 2, "bank": 0},
            ),
            TouchSubpage(
                title="Env: Flt Shape",
                label="Flt Shape",
                controls=self._resolve_items([
                    ("{s}_env2_attack_shape", "Atk Curv"),
                    ("{s}_env2_decay_shape", "Dec Curv"),
                    ("{s}_env2_release_shape", "Rel Curv"),
                    ("{s}_env2_mode", "Flt Mode"),
                ]),
                meta={"section": "Env", "env": 2, "bank": 1},
            ),
        ]

        lfo_subs = self._build_lfo_subs("LFO", 0, "L")
        slfo_subs = self._build_lfo_subs("SLFO", 6, "SL")

        fx_subs = []
        for idx, (slot_lbl, fx_key) in enumerate(self._fx_slots()):
            pnames = self._fx_param_names(fx_key)
            def _fxl(i, sl=slot_lbl, pn=pnames):
                nm = pn[i] if i < len(pn) and pn[i] != "—" else f"P{i + 1}"
                return f"{sl} {nm}"
            fx_subs.append(
                TouchSubpage(
                    title=f"FX: {slot_lbl} P1-4",
                    label=f"{slot_lbl} P1-4",
                    controls=self._resolve_items([
                        (f"{fx_key}_p0", _fxl(0)),
                        (f"{fx_key}_p1", _fxl(1)),
                        (f"{fx_key}_p2", _fxl(2)),
                        (f"{fx_key}_p3", _fxl(3)),
                    ]),
                    meta={"section": "FX", "fx_idx": idx, "fx_key": fx_key, "bank": 0},
                )
            )
            fx_subs.append(
                TouchSubpage(
                    title=f"FX: {slot_lbl} P5-8",
                    label=f"{slot_lbl} P5-8",
                    controls=self._resolve_items([
                        (f"{fx_key}_p4", _fxl(4)),
                        (f"{fx_key}_p5", _fxl(5)),
                        (f"{fx_key}_p6", _fxl(6)),
                        (f"{fx_key}_p7", _fxl(7)),
                    ]),
                    meta={"section": "FX", "fx_idx": idx, "fx_key": fx_key, "bank": 1},
                )
            )
            fx_subs.append(
                TouchSubpage(
                    title=f"FX: {slot_lbl} P9-12",
                    label=f"{slot_lbl} P9-12",
                    controls=self._resolve_items([
                        (f"{fx_key}_p8", _fxl(8)),
                        (f"{fx_key}_p9", _fxl(9)),
                        (f"{fx_key}_p10", _fxl(10)),
                        (f"{fx_key}_p11", _fxl(11)),
                    ]),
                    meta={"section": "FX", "fx_idx": idx, "fx_key": fx_key, "bank": 2},
                )
            )

        mix_subs = [
            TouchSubpage(
                title="Mix: Osc",
                label="Osc Mix",
                controls=self._resolve_items([
                    ("{s}_level_o1", "Osc 1"),
                    ("{s}_level_o2", "Osc 2"),
                    ("{s}_level_o3", "Osc 3"),
                    ("{s}_level_noise", "Noise"),
                ]),
                meta={"section": "Mix", "bank": 0},
            ),
            TouchSubpage(
                title="Mix: FM/Ring",
                label="FM / Ring",
                controls=self._resolve_items([
                    ("{s}_level_ring12", "Ring 1x2"),
                    ("{s}_level_ring23", "Ring 2x3"),
                    ("{s}_fm_depth", "FM Depth"),
                    ("{s}_fm_switch", "FM Route"),
                ]),
                meta={"section": "Mix", "bank": 1},
            ),
            TouchSubpage(
                title="Mix: Tone",
                label="Noise/PFG",
                controls=self._resolve_items([
                    ("{s}_level_pfg", "PreFltGn"),
                    ("{s}_noisecol", "Noise Col"),
                    ("{s}_mute_ring23", "R23 Mute"),
                    ("{s}_route_ring23", "R23 Rte"),
                ]),
                meta={"section": "Mix", "bank": 2},
            ),
            TouchSubpage(
                title="Mix: Mute",
                label="Mute",
                controls=self._resolve_items([
                    ("{s}_mute_o1", "O1 Mute"),
                    ("{s}_mute_o2", "O2 Mute"),
                    ("{s}_mute_o3", "O3 Mute"),
                    ("{s}_mute_noise", "N Mute"),
                ]),
                meta={"section": "Mix", "bank": 3},
            ),
            TouchSubpage(
                title="Mix: Solo",
                label="Solo",
                controls=self._resolve_items([
                    ("{s}_solo_o1", "O1 Solo"),
                    ("{s}_solo_o2", "O2 Solo"),
                    ("{s}_solo_o3", "O3 Solo"),
                    ("{s}_solo_noise", "N Solo"),
                ]),
                meta={"section": "Mix", "bank": 4},
            ),
            TouchSubpage(
                title="Mix: Route",
                label="Flt Route",
                controls=self._resolve_items([
                    ("{s}_route_o1", "O1 Route"),
                    ("{s}_route_o2", "O2 Route"),
                    ("{s}_route_o3", "O3 Route"),
                    ("{s}_route_noise", "N Route"),
                ]),
                meta={"section": "Mix", "bank": 5},
            ),
            TouchSubpage(
                title="Mix: Ring M/S",
                label="Ring M/S",
                controls=self._resolve_items([
                    ("{s}_mute_ring12", "R12 Mute"),
                    ("{s}_solo_ring12", "R12 Solo"),
                    ("{s}_route_ring12", "R12 Rte"),
                    ("{s}_solo_ring23", "R23 Solo"),
                ]),
                meta={"section": "Mix", "bank": 6},
            ),
            TouchSubpage(
                title="Mix: Sends",
                label="FX Sends",
                controls=self._resolve_items([
                    ("{s}_send_fx_1", "FX 1 Send"),
                    ("{s}_send_fx_2", "FX 2 Send"),
                    ("{s}_send_fx_3", "FX 3 Send"),
                    ("{s}_send_fx_4", "FX 4 Send"),
                ]),
                meta={"section": "Mix", "bank": 2},
            ),
            TouchSubpage(
                title="Mix: FX Ret",
                label="FX Ret",
                controls=self._resolve_items([
                    ("volume_FX1", "FX 1 Ret"),
                    ("volume_FX2", "FX 2 Ret"),
                    ("volume_FX3", "FX 3 Ret"),
                    ("volume_FX4", "FX 4 Ret"),
                ]),
                meta={"section": "Mix", "bank": 3},
            ),
            TouchSubpage(
                title="Mix: Master",
                label="Master",
                controls=self._resolve_items([
                    ("{s}_volume", "Scene Vol"),
                    ("{s}_pan", "Scene Pan"),
                    ("{s}_pan2", "Width"),
                    ("volume", "Master"),
                ]),
                meta={"section": "Mix", "bank": 4},
            ),
        ]

        sections = [
            TouchSection("Macro", "", macro_subs),
            TouchSection("Osc", "", osc_subs),
            TouchSection("Flt", "", flt_subs),
            TouchSection("Env", "", env_subs),
            TouchSection("LFO", "", lfo_subs),
            TouchSection("SLFO", "", slfo_subs),
            TouchSection("FX", "", fx_subs),
            TouchSection("Mix", "", mix_subs),
        ]

        # Build compact More section excluding inactive-scene duplicates and already-covered params
        covered = set()
        for sec in sections:
            for sub in sec.subpages:
                for z in sub.controls:
                    covered.add(id(z))
        # Also mark filter/fx type params accessed via steppers as covered
        for extra_k in ("{s}_filter1_type", "{s}_filter2_type"):
            z = self._get_zctrl(extra_k)
            if z is not None:
                covered.add(id(z))
        for _, fx_k in self._fx_slots():
            z = self._get_zctrl(f"{fx_k}_type")
            if z is not None:
                covered.add(id(z))

        rem = []
        cdict = getattr(self.processor, "controllers_dict", None) or {}
        for sym, z in cdict.items():
            if z is None or id(z) in covered:
                continue
            if self._is_other_scene_ctrl(sym):
                continue
            rem.append(z)
        if rem:
            more_subs = []
            for i in range(0, len(rem), 4):
                pnum = i // 4 + 1
                more_subs.append(
                    TouchSubpage(
                        title=f"More {pnum}",
                        label=f"More {pnum}",
                        controls=rem[i : i + 4],
                        meta={"fallback": True},
                    )
                )
            sections.append(TouchSection("More", "", more_subs, is_fallback=True))
        return sections

    def set_touch_sections(
        self,
        sections,
        include_remaining=True,
        remaining_title="More",
        refresh_host=True,
    ):
        # We already built our scene-filtered More section inside _build_sections()
        return super().set_touch_sections(
            sections,
            include_remaining=False,
            remaining_title=remaining_title,
            refresh_host=refresh_host,
        )

    def on_processor_changed(self, processor):
        self._index_controllers()

    def build_sections(self):
        return self._build_sections()

    def on_page_selected(self, sec_idx, sub_idx, subpage):
        osc = subpage.meta.get("osc")
        if osc is not None:
            self.osc_idx = osc
        lfo_local = subpage.meta.get("lfo_local")
        if lfo_local is not None:
            if subpage.meta.get("section") == "SLFO":
                self.slfo_idx = lfo_local
            else:
                self.lfo_idx = lfo_local
        fx_idx = subpage.meta.get("fx_idx")
        if fx_idx is not None:
            self.fx_slot_idx = fx_idx

    # ------------------------------------------------------------------
    # Custom Actions (Scene A/B, Osc/Filter/FX Type Step, LFO Shape)
    # ------------------------------------------------------------------

    def _toggle_scene(self):
        cur_title = self.active_page_title
        self.scene = 1 - self.scene
        self._apply_surge_palette()
        self.set_touch_sections(self.build_sections())
        if cur_title and cur_title in self._page_index_map:
            self.select_page(cur_title)

    def _set_osc_type(self, oi, nxt):
        z = self._get_zctrl(f"{{s}}_osc{oi}_type")
        if z is None:
            return
        nxt = max(0, min(len(OSC_TYPES) - 1, int(nxt)))
        _set_enum_idx(z, nxt, len(OSC_TYPES))
        pnames = OSC_PARAM_NAMES.get(nxt, OSC_PARAM_NAMES[0])
        sc_tag = "A" if self.scene == 0 else "B"
        for idx, pname in enumerate(pnames):
            zp = self._get_zctrl(f"{{s}}_osc{oi}_param{idx}")
            if zp is not None:
                zp.short_name = f"{sc_tag}:O{oi} {pname}"

    def _step_osc_type(self, oi, delta):
        z = self._get_zctrl(f"{{s}}_osc{oi}_type")
        if z is None:
            return
        cur = _enum_idx(z, len(OSC_TYPES))
        self._set_osc_type(oi, (cur + delta) % len(OSC_TYPES))

    def _set_filter_type(self, fi, nxt):
        z = self._get_zctrl(f"{{s}}_filter{fi}_type")
        if z is None:
            return
        nxt = max(0, min(len(FILTER_TYPES) - 1, int(nxt)))
        _set_enum_idx(z, nxt, len(FILTER_TYPES))

    def _step_filter_type(self, fi, delta):
        z = self._get_zctrl(f"{{s}}_filter{fi}_type")
        if z is None:
            return
        cur = _enum_idx(z, len(FILTER_TYPES))
        self._set_filter_type(fi, (cur + delta) % len(FILTER_TYPES))

    def _set_fx_type(self, fx_key, nxt):
        z = self._get_zctrl(f"{fx_key}_type")
        if z is None:
            return
        nxt = max(0, min(len(FX_TYPES) - 1, int(nxt)))
        _set_enum_idx(z, nxt, len(FX_TYPES))
        for sl, fk in self._fx_slots():
            if fk == fx_key:
                self._sync_fx_short_names(fx_key, sl)
                break

    def _step_fx_type(self, fx_key, delta):
        z = self._get_zctrl(f"{fx_key}_type")
        if z is None:
            return
        cur = _enum_idx(z, len(FX_TYPES))
        self._set_fx_type(fx_key, (cur + delta) % len(FX_TYPES))

    def _toggle_eco(self):
        """Cycle CPU-saving mode: Off -> ECO -> ECO+ -> Off (restores original values)."""
        if self.eco_level >= 2:
            for key, orig_val in self._eco_backup.items():
                z = self._get_zctrl(key)
                if z is not None:
                    z.set_value(orig_val, send=True)
            self._eco_backup.clear()
            self.eco_level = 0
            return

        next_level = self.eco_level + 1
        backup = dict(self._eco_backup)

        def set_with_backup(key, norm_val):
            z = self._get_zctrl(key)
            if z is None:
                return
            cur_n = zctrl_norm(z)
            if abs(cur_n - norm_val) > 1e-4:
                if key not in backup:
                    backup[key] = getattr(z, "value", cur_n)
                set_zctrl_norm(z, norm_val)

        # 1. Cap polyphony limit (Surge polylimit spans 2..64 voices)
        poly_cap = 6 if next_level == 1 else 4
        z_poly = self._get_zctrl("polylimit")
        if z_poly is not None:
            cur_voices = int(round(2 + zctrl_norm(z_poly) * 62))
            if cur_voices > poly_cap:
                set_with_backup("polylimit", (poly_cap - 2) / 62.0)

        # 2. Trim unison voices (param6 on unison-capable oscillators)
        unison_types = {0, 1, 2, 3, 4, 9, 10}
        max_uni_norm = 0.15 if next_level == 1 else 0.0  # ~2-3 voices in ECO, 1 voice in ECO+
        for sc in ("a", "b"):
            for oi in (1, 2, 3):
                zt = self._get_zctrl(f"{sc}_osc{oi}_type")
                if _enum_idx(zt, len(OSC_TYPES)) in unison_types:
                    zu = self._get_zctrl(f"{sc}_osc{oi}_param6")
                    if zu is not None and zctrl_norm(zu) > max_uni_norm:
                        set_with_backup(f"{sc}_osc{oi}_param6", max_uni_norm)

        # 3. In ECO+, bypass internal FX chain for maximum CPU savings
        if next_level >= 2:
            z_byp = self._get_zctrl("fx_bypass")
            if z_byp is not None and zctrl_norm(z_byp) < 0.5:
                set_with_backup("fx_bypass", 1.0)

        self._eco_backup = backup
        self.eco_level = next_level

    def on_custom_press(self, kind, payload, event):
        if kind == "scene_toggle":
            self._toggle_scene()
            return True
        if kind == "eco_toggle":
            self._toggle_eco()
            return True
        if kind == "osc_type_step":
            oi, delta = payload
            self._step_osc_type(oi, delta)
            return True
        if kind == "osc_type_pick":
            oi = payload
            self.open_picker(
                f"Osc {oi} Type",
                OSC_TYPES,
                self._osc_type_idx(oi),
                lambda idx, _oi=oi: self._set_osc_type(_oi, idx),
            )
            return True
        if kind == "flt_type_step":
            fi, delta = payload
            self._step_filter_type(fi, delta)
            return True
        if kind == "flt_type_pick":
            fi = payload
            z_ft = self._get_zctrl(f"{{s}}_filter{fi}_type")
            self.open_picker(
                f"Filter {fi} Type",
                FILTER_TYPES,
                _enum_idx(z_ft, len(FILTER_TYPES)),
                lambda idx, _fi=fi: self._set_filter_type(_fi, idx),
            )
            return True
        if kind == "fx_type_step":
            fx_key, delta = payload
            self._step_fx_type(fx_key, delta)
            return True
        if kind == "fx_type_pick":
            cur_key, cur_lbl = payload
            z_t = self._get_zctrl(f"{cur_key}_type")
            self.open_picker(
                f"FX {cur_lbl} Type",
                FX_TYPES,
                _enum_idx(z_t, len(FX_TYPES)),
                lambda idx, _fk=cur_key: self._set_fx_type(_fk, idx),
            )
            return True
        if kind == "lfo_shape_set":
            lfo_global, idx = payload
            z = self._get_zctrl(f"{{s}}_lfo{lfo_global}_shape")
            _set_enum_idx(z, idx, len(LFO_SHAPES))
            return True
        return False

    # ------------------------------------------------------------------
    # Signature Surge XT Styled Controls (overrides ZynthianTouchWidget)
    # ------------------------------------------------------------------

    def _draw_surge_card(self, x0, y0, x1, y1, active=False, accent=None, enc_idx=None):
        """Hardware beveled Surge XT module panel with top highlight and subtle teal encoder rail/badge."""
        c = self.widget_canvas
        enc_col = SURGE_TEAL
        c.create_rectangle(
            x0, y0, x1, y1,
            fill=self.pal["panel"],
            outline=mix_hex(self.pal["border"], enc_col, 0.05) if active else self.pal["border"],
            width=1,
        )
        # Subtle top bevel highlight
        c.create_line(x0 + 1, y0 + 1, x1 - 1, y0 + 1, fill=self.pal["bevel"], width=1)
        if active:
            c.create_rectangle(
                x0 + 1, y0 + 3, x0 + 3, y1 - 3,
                fill=mix_hex(self.pal["panel"], enc_col, 0.35),
                outline="",
            )
            if enc_idx is not None:
                bx0, by0 = x0 + 6, y0 + 4
                bw, bh = 13, 13
                c.create_rectangle(bx0, by0, bx0 + bw, by0 + bh, fill=mix_hex(self.pal["panel"], enc_col, 0.25), outline=enc_col, width=1)
                c.create_text(
                    bx0 + bw * 0.5, by0 + bh * 0.5,
                    text=str(int(enc_idx) + 1),
                    fill=enc_col,
                    font=self.fit_font("4", bw - 2, 8, bold=True),
                )

    def _draw_lcd_value(self, x1, cy, text, max_w, fsz, accent=None):
        """Clean right-aligned Surge XT parameter value readout without a dark backing box."""
        c = self.widget_canvas
        est_w = max(36.0, min(max_w, len(str(text)) * (fsz * 0.72) + 8.0))
        c.create_text(
            x1, cy,
            text=text,
            fill=self.pal["text"],
            anchor="e",
            font=self.fit_font(text, max(16, max_w), fsz, bold=True),
        )
        return x1 - est_w

    def _draw_surge_slider_cap(self, cx, cy, cap_h, accent, vertical=False):
        """Authentic Surge XT circular handle: solid accent disc with dark center notch."""
        c = self.widget_canvas
        r = max(8.5, min(11.5, cap_h * 0.48))
        # Subtle drop shadow
        c.create_oval(
            cx - r - 1.0, cy - r + 0.5, cx + r + 1.0, cy + r + 2.0,
            fill="#04070c", outline="",
        )
        # Solid Surge XT colored circle with dark rim
        c.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            fill=accent, outline="#0c1018", width=1.6,
        )
        # Crisp dark notch: vertical '|' on horizontal sliders, horizontal '-' on vertical faders
        notch = r * 0.48
        if vertical:
            c.create_line(cx - notch, cy, cx + notch, cy, fill="#11161f", width=2.2)
        else:
            c.create_line(cx, cy - notch, cx, cy + notch, fill="#11161f", width=2.2)

    def draw_slider(
        self,
        x0,
        y0,
        x1,
        y1,
        zctrl,
        label=None,
        accent=None,
        enc_idx=None,
        fmt=None,
    ):
        """Surge XT horizontal slider: beveled card, LCD readout, slim groove & circular handle."""
        c = self.widget_canvas
        accent = accent or self.pal["accent"]
        lbl = label if label is not None else getattr(zctrl, "short_name", None) or getattr(zctrl, "name", "")
        val_txt = format_zctrl_value(zctrl, fmt=fmt)
        norm = zctrl_norm(zctrl)

        self._draw_surge_card(x0, y0, x1, y1, active=(enc_idx is not None), accent=accent, enc_idx=enc_idx)
        h = max(30.0, y1 - y0)
        compact = h < 66.0
        pad = 9 if compact else 12
        lbl_x0 = x0 + (23 if enc_idx is not None else pad)
        if compact:
            text_y = y0 + max(10.0, h * 0.28)
            cy = y0 + h * 0.72
            ty0, ty1 = cy - 2.0, cy + 2.0
            val_fsz, lbl_fsz = 10, 10
            cap_h = max(14.0, min(17.0, h * 0.36))
        else:
            block_h = 26.0 + 16.0 + 8.0
            top = y0 + max(8.0, (h - block_h) * 0.5)
            text_y = top + 11.0
            ty0 = top + 34.0
            ty1 = min(y1 - 14.0, ty0 + 4.0)
            cy = (ty0 + ty1) * 0.5
            val_fsz = 12 if h >= 72 else 10
            lbl_fsz = 11 if h >= 72 else 10
            cap_h = 20.0

        lcd_x0 = self._draw_lcd_value(x1 - pad, text_y, val_txt, max(44.0, (x1 - x0) * 0.42), val_fsz, accent)
        lbl_w = max(24.0, lcd_x0 - (lbl_x0 + 4))
        c.create_text(
            lbl_x0, text_y, text=lbl,
            fill=self.pal["text_sub"], anchor="w",
            font=self.fit_font(lbl, lbl_w, lbl_fsz, bold=True),
        )

        tx0 = x0 + pad + 4
        tx1 = x1 - pad - 4

        # Scale ticks above the thin dark groove (Surge XT Dark skin style)
        for k in range(0, 9):
            gx = tx0 + (tx1 - tx0) * (k / 8.0)
            tlen = (4 if k in (0, 4, 8) else 2) if compact else (5 if k in (0, 4, 8) else 3)
            c.create_line(gx, ty0 - tlen - 2, gx, ty0 - 2, fill=self.pal["border_hi"] if k in (0, 4, 8) else self.pal["border"], width=1)

        # Thin dark recessed slot
        c.create_rectangle(tx0, ty0, tx1, ty1, fill="#05080d", outline=self.pal["border"], width=1)
        fx1 = tx0 + (tx1 - tx0) * norm
        if fx1 > tx0 + 2:
            c.create_line(tx0 + 1, cy, fx1, cy, fill=mix_hex("#05080d", accent, 0.45), width=2)

        dnorm = self._default_norm(zctrl)
        if dnorm is not None:
            dx = tx0 + (tx1 - tx0) * dnorm
            c.create_line(dx, ty1 + 2, dx, ty1 + (4 if compact else 6), fill=self.pal["dim"], width=1)

        thumb_x = max(tx0 + 8, min(tx1 - 8, fx1))
        self._draw_surge_slider_cap(thumb_x, cy, cap_h, accent, vertical=False)

        self.add_hitbox(x0, y0, x1, y1, "slider", {"zctrl": zctrl, "x0": tx0, "x1": tx1})

    def draw_bipolar_slider(
        self,
        x0,
        y0,
        x1,
        y1,
        zctrl,
        label=None,
        accent=None,
        enc_idx=None,
        fmt=None,
        center=0.5,
    ):
        """Surge XT center-zero bipolar slider with LCD readout and circular handle."""
        c = self.widget_canvas
        accent = accent or self.pal["accent"]
        lbl = label if label is not None else getattr(zctrl, "short_name", None) or getattr(zctrl, "name", "")
        val_txt = format_zctrl_value(zctrl, fmt=fmt)
        norm = zctrl_norm(zctrl)

        self._draw_surge_card(x0, y0, x1, y1, active=(enc_idx is not None), accent=accent, enc_idx=enc_idx)
        h = max(30.0, y1 - y0)
        compact = h < 66.0
        pad = 9 if compact else 12
        lbl_x0 = x0 + (23 if enc_idx is not None else pad)
        if compact:
            text_y = y0 + max(10.0, h * 0.28)
            cy = y0 + h * 0.72
            ty0, ty1 = cy - 2.0, cy + 2.0
            val_fsz, lbl_fsz = 10, 10
            cap_h = max(14.0, min(17.0, h * 0.36))
        else:
            block_h = 26.0 + 16.0 + 8.0
            top = y0 + max(8.0, (h - block_h) * 0.5)
            text_y = top + 11.0
            ty0 = top + 34.0
            ty1 = min(y1 - 14.0, ty0 + 4.0)
            cy = (ty0 + ty1) * 0.5
            val_fsz = 12 if h >= 72 else 10
            lbl_fsz = 11 if h >= 72 else 10
            cap_h = 20.0

        lcd_x0 = self._draw_lcd_value(x1 - pad, text_y, val_txt, max(44.0, (x1 - x0) * 0.42), val_fsz, accent)
        lbl_w = max(24.0, lcd_x0 - (lbl_x0 + 4))
        c.create_text(
            lbl_x0, text_y, text=lbl,
            fill=self.pal["text_sub"], anchor="w",
            font=self.fit_font(lbl, lbl_w, lbl_fsz, bold=True),
        )

        tx0 = x0 + pad + 4
        tx1 = x1 - pad - 4

        for k in range(0, 9):
            gx = tx0 + (tx1 - tx0) * (k / 8.0)
            tlen = (4 if k in (0, 4, 8) else 2) if compact else (5 if k in (0, 4, 8) else 3)
            c.create_line(gx, ty0 - tlen - 2, gx, ty0 - 2, fill=self.pal["border_hi"] if k in (0, 4, 8) else self.pal["border"], width=1)

        c.create_rectangle(tx0, ty0, tx1, ty1, fill="#05080d", outline=self.pal["border"], width=1)
        cx = tx0 + (tx1 - tx0) * max(0.0, min(1.0, float(center)))
        vx = tx0 + (tx1 - tx0) * norm
        fx0, fx1 = (cx, vx) if vx >= cx else (vx, cx)
        if fx1 - fx0 > 1.5:
            c.create_line(fx0, cy, fx1, cy, fill=mix_hex("#05080d", accent, 0.55), width=2)
        c.create_line(cx, ty0 - 5, cx, ty1 + 5, fill=self.pal["text_sub"], width=1)

        thumb_x = max(tx0 + 8, min(tx1 - 8, vx))
        self._draw_surge_slider_cap(thumb_x, cy, cap_h, accent, vertical=False)

        self.add_hitbox(x0, y0, x1, y1, "slider", {"zctrl": zctrl, "x0": tx0, "x1": tx1})

    def draw_vfader(
        self,
        x0,
        y0,
        x1,
        y1,
        zctrl,
        label=None,
        accent=None,
        enc_idx=None,
        fmt=None,
    ):
        """Surge XT mixer vertical fader with scale ticks, metallic cap & LCD readout."""
        c = self.widget_canvas
        accent = accent or self.pal["accent"]
        lbl = label if label is not None else getattr(zctrl, "short_name", None) or getattr(zctrl, "name", "")
        val_txt = format_zctrl_value(zctrl, fmt=fmt)
        norm = zctrl_norm(zctrl)

        active = enc_idx is not None
        c.create_rectangle(
            x0, y0, x1, y1,
            fill=self.pal["panel"],
            outline=mix_hex(self.pal["border"], SURGE_TEAL, 0.05) if active else self.pal["border"],
            width=1,
        )
        c.create_line(x0 + 1, y0 + 1, x1 - 1, y0 + 1, fill=self.pal["bevel"], width=1)
        if active:
            c.create_rectangle(
                x0 + 2, y0 + 1, x1 - 2, y0 + 3,
                fill=mix_hex(self.pal["panel"], SURGE_TEAL, 0.35),
                outline="",
            )

        cx = (x0 + x1) * 0.5
        inner_w = max(18, x1 - x0 - 8)
        c.create_text(
            cx, y0 + 16, text=lbl,
            fill=self.pal["text"] if active else self.pal["text_sub"],
            font=self.fit_font(lbl, inner_w, 11, bold=True),
        )

        ty0 = y0 + 30
        ty1 = y1 - 32
        slot_w = 4.0
        tx0 = cx - slot_w * 0.5
        tx1 = cx + slot_w * 0.5

        for k in range(0, 9):
            gy = ty1 - (ty1 - ty0) * (k / 8.0)
            tlen = 5 if k in (0, 4, 8) else 3
            c.create_line(tx0 - tlen - 4, gy, tx0 - 4, gy, fill=self.pal["border_hi"] if k in (0, 4, 8) else self.pal["border"], width=1)
            c.create_line(tx1 + 4, gy, tx1 + tlen + 4, gy, fill=self.pal["border_hi"] if k in (0, 4, 8) else self.pal["border"], width=1)

        c.create_rectangle(tx0, ty0, tx1, ty1, fill="#05080d", outline=self.pal["border"], width=1)
        fy0 = ty1 - (ty1 - ty0) * norm
        if ty1 > fy0 + 2:
            c.create_line(cx, fy0, cx, ty1 - 1, fill=mix_hex("#05080d", accent, 0.45), width=2)

        # Authentic Surge XT circular vertical fader handle with horizontal notch
        cap_y = max(ty0 + 9, min(ty1 - 9, fy0))
        self._draw_surge_slider_cap(cx, cap_y, min((x1 - x0) * 0.48, 20.0), accent, vertical=True)

        # Bottom value readout (no dark box)
        c.create_text(
            cx, y1 - 14.5, text=val_txt,
            fill=self.pal["text"] if active else self.pal["text_sub"],
            font=self.fit_font(val_txt, max(16, x1 - x0 - 12), 10, bold=True),
        )

        self.add_hitbox(x0, y0, x1, y1, "vfader", {"zctrl": zctrl, "y0": ty0, "y1": ty1})

    def draw_toggle(self, x0, y0, x1, y1, zctrl, label=None, accent=None, enc_idx=None):
        """Surge XT hardware LED toggle switch."""
        c = self.widget_canvas
        accent = accent or self.pal["accent"]
        lbl = label if label is not None else getattr(zctrl, "short_name", None) or getattr(zctrl, "name", "")
        is_on = zctrl_norm(zctrl) >= 0.5
        self._draw_surge_card(x0, y0, x1, y1, active=(enc_idx is not None), accent=accent, enc_idx=enc_idx)

        pad = 12
        lbl_x0 = x0 + (23 if enc_idx is not None else pad)
        cy = (y0 + y1) * 0.5
        # LED indicator pill on right
        pill_w = min(74.0, (x1 - x0) * 0.34)
        pill_h = min(32.0, (y1 - y0) * 0.52)
        px0 = x1 - pad - pill_w
        px1 = x1 - pad
        py0 = cy - pill_h * 0.5
        py1 = cy + pill_h * 0.5
        c.create_rectangle(
            px0, py0, px1, py1,
            fill=mix_hex(accent, self.pal["panel"], 0.72) if is_on else self.pal["panel"],
            outline=accent if is_on else self.pal["border"],
            width=1,
        )
        if is_on:
            c.create_rectangle(px0 + 3, py1 - 3, px1 - 3, py1, fill=accent, outline="")
        c.create_text(
            (px0 + px1) * 0.5, cy,
            text="ON" if is_on else "OFF",
            fill=self.pal["text"] if is_on else self.pal["dim"],
            font=self.fit_font("OFF", pill_w - 8, 11, bold=True),
        )
        c.create_text(
            lbl_x0, cy, text=lbl,
            fill=self.pal["text"] if is_on else self.pal["text_sub"],
            anchor="w",
            font=self.fit_font(lbl, max(24, px0 - (lbl_x0 + 6)), 12, bold=True),
        )
        self.add_hitbox(x0, y0, x1, y1, "toggle", {"zctrl": zctrl})

    # ------------------------------------------------------------------
    # Layout & Rendering
    # ------------------------------------------------------------------

    def state_snapshot(self):
        oi = self.osc_idx + 1
        _, fx_k = self._fx_slots()[min(self.fx_slot_idx, len(self._fx_slots()) - 1)]
        return (
            super().state_snapshot(),
            self.scene,
            self.eco_level,
            self.osc_idx,
            self.lfo_idx,
            self.slfo_idx,
            self.fx_slot_idx,
            self._osc_type_idx(oi),
            _enum_idx(self._get_zctrl("{s}_filter1_type"), len(FILTER_TYPES)),
            _enum_idx(self._get_zctrl("{s}_filter2_type"), len(FILTER_TYPES)),
            _enum_idx(self._get_zctrl(f"{fx_k}_type"), len(FX_TYPES)),
        )

    def header_height(self):
        h = max(1, int(self.height))
        return max(46, min(56, int(h * 0.135)))

    def _subbar_height(self):
        h = max(1, int(self.height))
        return max(40, min(48, int(h * 0.11)))

    def _draw_macro_knobs_icon(self, bx0, y0, bx1, y1, active, accent):
        """Draw a compact 2x2 rotary-knob icon for the Macro header tab."""
        c = self.widget_canvas
        cx = (bx0 + bx1) * 0.5
        cy = (y0 + y1) * 0.5 - (1 if active else 0)
        tw = max(12.0, bx1 - bx0)
        th = max(12.0, y1 - y0)
        r = max(3.2, min(5.2, min(tw * 0.16, th * 0.125)))
        off = r * 1.45
        ring_col = self.pal["text"] if active else self.pal["dim"]
        fill_col = self.pal["panel"] if active else self.pal["track"]
        ptr_col = accent if active else self.pal["dim"]
        knobs = (
            (-1.0, -1.0, -2.1),
            (1.0, -1.0, -0.7),
            (-1.0, 1.0, -1.5),
            (1.0, 1.0, -0.4),
        )
        for sx, sy, ang in knobs:
            kx = cx + sx * off
            ky = cy + sy * off
            c.create_oval(
                kx - r, ky - r, kx + r, ky + r,
                fill=fill_col, outline=ring_col, width=1.4,
            )
            c.create_line(
                kx, ky,
                kx + math.cos(ang) * (r - 0.5),
                ky + math.sin(ang) * (r - 0.5),
                fill=ptr_col, width=1.6,
            )

    def draw_section_tab_content(self, bx0, y0, bx1, y1, sec, active, accent):
        """Use the 2x2 mini rotary-knob icon for Macro; uniform font sizing for all tabs."""
        if sec.title == "Macro":
            self._draw_macro_knobs_icon(bx0, y0, bx1, y1, active, accent)
            return
        c = self.widget_canvas
        fsz = max(9, min(12, int((y1 - y0) * 0.30)))
        c.create_text(
            (bx0 + bx1) * 0.5,
            (y0 + y1) * 0.5 - (1 if active else 0),
            text=sec.title,
            fill=self.pal["text"] if active else self.pal["dim"],
            font=self.fit_font(sec.title, max(10, bx1 - bx0 - 2), fsz, bold=active),
        )

    def _draw_eco_toggle(self, x0, y0, x1, y1):
        """Render ECO / ECO+ as a mode toggle button with a glowing LED dot (not a tab underline)."""
        c = self.widget_canvas
        eco_lbl = "ECO+" if self.eco_level >= 2 else "ECO"
        active = self.eco_level > 0
        led_col = SURGE_ORANGE_HI if self.eco_level >= 2 else (SURGE_TEAL if self.eco_level == 1 else self.pal["dim"])
        fill = mix_hex(self.pal["panel"], led_col, 0.22) if active else self.pal["track"]
        outline = led_col if active else self.pal["border"]
        c.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=1.5 if active else 1)
        cy = (y0 + y1) * 0.5
        dot_x = x0 + 9.0
        dot_r = 3.2
        c.create_oval(
            dot_x - dot_r, cy - dot_r, dot_x + dot_r, cy + dot_r,
            fill=led_col if active else "",
            outline=led_col, width=1.3,
        )
        fsz = max(8, min(11, int((y1 - y0) * 0.27)))
        c.create_text(
            (dot_x + dot_r + 2 + x1 - 2) * 0.5, cy,
            text=eco_lbl,
            fill=self.pal["text"] if active else self.pal["dim"],
            font=self.fit_font(eco_lbl, max(12, x1 - dot_x - 8), fsz, bold=active),
        )
        self.add_hitbox(x0, y0, x1, y1, "eco_toggle", None)

    def draw_frame(self):
        w, h = self.width, self.height
        if w < 80 or h < 60:
            return
        pad = 6
        gap = 5
        hdr_h = self.header_height()
        sc_lbl = "A" if self.scene == 0 else "B"
        sc_col = SURGE_ORANGE if self.scene == 0 else SURGE_BLUE
        eco_w = 56
        self.draw_header_tabs(
            pad,
            pad,
            w - pad - eco_w - 5,
            pad + hdr_h,
            left_slot=(38, sc_lbl, True, sc_col, "scene_toggle", None),
            right_slot=None,
            gap=2,
            min_tab_w=42.0,
        )
        self._draw_eco_toggle(w - pad - eco_w, pad, w - pad, pad + hdr_h)
        body_y0 = pad + hdr_h + gap
        if self.is_fallback_page:
            self.draw_fallback_page(pad, body_y0, w - pad, h - pad)
        else:
            self.draw_custom_body(pad, body_y0, w - pad, h - pad)

    def _subpage_by_title(self, sec, title):
        for s in sec.subpages:
            if s.title == title:
                return s
        return None

    def _draw_group_bar(self, x0, y0, x1, y1, accent, items):
        """Draw a single full-width segmented bar: items = [(label, is_active, target_page_title), ...]."""
        c = self.widget_canvas
        gap = 4
        c.create_rectangle(x0, y0, x1, y1, fill=self.pal["track"], outline=self.pal["border"], width=1)
        n = max(1, len(items))
        bw = (x1 - x0 - 4 - gap * (n - 1)) / float(n)
        fsz = max(9, min(13, int((y1 - y0) * 0.33)))
        for i, (lbl, sel, page_title) in enumerate(items):
            bx0 = x0 + 2 + i * (bw + gap)
            bx1 = bx0 + bw
            if sel:
                c.create_rectangle(bx0, y0 + 2, bx1, y1 - 2, fill=self.pal["panel_hi"], outline=self.pal["border_hi"], width=1)
                c.create_rectangle(bx0 + 3, y1 - 4, bx1 - 3, y1 - 2, fill=accent, outline="")
            c.create_text(
                (bx0 + bx1) * 0.5, (y0 + y1) * 0.5, text=lbl,
                fill=self.pal["text"] if sel else self.pal["dim"],
                font=self.fit_font(lbl, max(10, bw - 6), fsz, bold=sel),
            )
            self.add_hitbox(bx0, y0, bx1, y1, "subpage", page_title)

    def draw_custom_body(self, x0, y0, x1, y1):
        if not (0 <= self.active_section_idx < len(self._sections)):
            self.draw_fallback_page(x0, y0, x1, y1)
            return
        sec = self._sections[self.active_section_idx]
        accent = self.pal["accent"]
        gap = 5
        sub_h = self._subbar_height()

        if sec.title == "Macro":
            self._draw_macro_body(x0, y0, x1, y1, accent, sub_h, gap, sec)
        elif sec.title == "Osc":
            self._draw_osc_body(x0, y0, x1, y1, accent, sub_h, gap, sec)
        elif sec.title == "Flt":
            self._draw_flt_section(x0, y0, x1, y1, accent, sub_h, gap, sec)
        elif sec.title == "Env":
            self._draw_env_body(x0, y0, x1, y1, accent, sub_h, gap, sec)
        elif sec.title == "LFO":
            self._draw_lfo_body(x0, y0, x1, y1, accent, sub_h, gap, "LFO", 0, "L", self.lfo_idx)
        elif sec.title == "SLFO":
            self._draw_lfo_body(x0, y0, x1, y1, accent, sub_h, gap, "SLFO", 6, "SL", self.slfo_idx)
        elif sec.title == "FX":
            self._draw_fx_body(x0, y0, x1, y1, accent, sub_h, gap, sec)
        elif sec.title == "Mix":
            self._draw_mix_body(x0, y0, x1, y1, accent, sub_h, gap, sec)
        else:
            self.draw_subpage_bar(x0, y0, x1, y0 + sub_h, gap=gap)
            self.draw_control_grid(x0, y0 + sub_h + gap, x1, y1, accent=accent)

    def _draw_macro_body(self, x0, y0, x1, y1, accent, sub_h, gap, sec):
        """Dense 8-control Macro screens: Macros 1-8 | Play & Voice | Global & Sys."""
        groups = [
            ("Macros 1-8", ("Macro: M 1-4", "Macro: M 5-8")),
            ("Play / Voice", ("Macro: Play", "Macro: Voice")),
            ("Global / Sys", ("Macro: Global", "Macro: System")),
        ]
        cur_g = 0
        for gi, (_, titles) in enumerate(groups):
            if self.active_page_title in titles:
                cur_g = gi
                break
        bar_items = [(lbl, gi == cur_g, titles[0]) for gi, (lbl, titles) in enumerate(groups)]
        self._draw_group_bar(x0, y0, x1, y0 + sub_h, accent, bar_items)
        subs = [self._subpage_by_title(sec, t) for t in groups[cur_g][1]]
        self.draw_multi_quad_grid(x0, y0 + sub_h + gap, x1, y1, subs, accent=accent, cols=2)

    def _draw_segmented_pair_bar(self, x0, y0, x1, y1, accent, left_items, right_items, right_frac=0.38):
        c = self.widget_canvas
        gap = 4
        split_gap = 12
        right_w = max(144, int((x1 - x0) * right_frac))
        left_x1 = x1 - right_w - split_gap
        fsz = max(11, min(14, int((y1 - y0) * 0.32)))

        c.create_rectangle(x0, y0, left_x1, y1, fill=self.pal["track"], outline=self.pal["border"], width=1)
        n_l = max(1, len(left_items))
        lw = (left_x1 - x0 - 4 - gap * (n_l - 1)) / float(n_l)
        for i, (lbl, sel, page_title) in enumerate(left_items):
            bx0 = x0 + 2 + i * (lw + gap)
            bx1 = bx0 + lw
            if sel:
                c.create_rectangle(bx0, y0 + 2, bx1, y1 - 2, fill=self.pal["panel_hi"], outline=self.pal["border_hi"], width=1)
                c.create_rectangle(bx0 + 3, y1 - 4, bx1 - 3, y1 - 2, fill=accent, outline="")
            c.create_text(
                (bx0 + bx1) * 0.5, (y0 + y1) * 0.5, text=lbl,
                fill=self.pal["text"] if sel else self.pal["dim"],
                font=self.fit_font(lbl, lw - 4, fsz, bold=sel),
            )
            self.add_hitbox(bx0, y0, bx1, y1, "subpage", page_title)

        # Subtle vertical divider between left selector and right sub-mode tabs
        div_x = left_x1 + split_gap * 0.5
        c.create_line(div_x, y0 + 6, div_x, y1 - 6, fill=self.pal["border_hi"], width=1)

        rx0 = x1 - right_w
        c.create_rectangle(rx0, y0, x1, y1, fill=mix_hex(self.pal["track"], self.pal["panel"], 0.45), outline=self.pal["border_hi"], width=1)
        n_r = max(1, len(right_items))
        rw = (right_w - 4 - gap * (n_r - 1)) / float(n_r)
        for i, (lbl, sel, page_title) in enumerate(right_items):
            mx0 = rx0 + 2 + i * (rw + gap)
            mx1 = mx0 + rw
            if sel:
                c.create_rectangle(mx0, y0 + 2, mx1, y1 - 2, fill=self.pal["panel_hi"], outline=self.pal["border_hi"], width=1)
                c.create_rectangle(mx0 + 3, y1 - 4, mx1 - 3, y1 - 2, fill=accent, outline="")
            c.create_text(
                (mx0 + mx1) * 0.5, (y0 + y1) * 0.5, text=lbl,
                fill=self.pal["text"] if sel else self.pal["dim"],
                font=self.fit_font(lbl, rw - 4, fsz, bold=sel),
            )
            self.add_hitbox(mx0, y0, mx1, y1, "subpage", page_title)

    # ------------------------------------------------------------------
    # Oscillator Tab (All params for OSC 1/2/3 on one dense screen)
    # ------------------------------------------------------------------

    def _draw_osc_body(self, x0, y0, x1, y1, accent, sub_h, gap, sec):
        oi = self.osc_idx + 1
        bar_items = [(f"OSC {i}", i == oi, f"Osc: O{i} Shape") for i in range(1, 4)]
        self._draw_group_bar(x0, y0, x1, y0 + sub_h, accent, bar_items)

        by0 = y0 + sub_h + gap
        c = self.widget_canvas
        t_idx = self._osc_type_idx(oi)
        t_name = OSC_TYPES[t_idx]
        pnames = OSC_PARAM_NAMES.get(t_idx, OSC_PARAM_NAMES[0])

        # Compact top row: Type stepper + Param 0 on left, Live Waveform + KeyTrk/Retrig pills on right
        top_h = max(92.0, (y1 - by0) * 0.34)
        mid_x = x0 + (x1 - x0) * 0.50
        nav_h = 34
        btn_w = 40
        self.draw_pill(x0, by0, x0 + btn_w, by0 + nav_h, "◀", False, accent, "osc_type_step", (oi, -1))
        self.draw_pill(mid_x - btn_w, by0, mid_x, by0 + nav_h, "▶", False, accent, "osc_type_step", (oi, 1))
        self.draw_rounded_rect(
            x0 + btn_w + 4, by0, mid_x - btn_w - 4, by0 + nav_h,
            radius=9.0, fill=self.pal["panel"], outline=self.pal["border"], width=1,
        )
        osc_txt = f"O{oi}: {t_name} ▾"
        c.create_text(
            (x0 + mid_x) * 0.5, by0 + nav_h * 0.5,
            text=osc_txt,
            fill=accent,
            font=self.fit_font(osc_txt, mid_x - x0 - 2 * btn_w - 14, 12, bold=True),
        )
        self.add_hitbox(x0 + btn_w + 4, by0, mid_x - btn_w - 4, by0 + nav_h, "osc_type_pick", oi)

        shape_act = self.active_page_title == f"Osc: O{oi} Shape"
        self.draw_slider(
            x0, by0 + nav_h + gap, mid_x, by0 + top_h,
            self._get_zctrl(f"{{s}}_osc{oi}_param0"),
            label=pnames[0], accent=accent, enc_idx=1 if shape_act else None, fmt=_fmt_pct,
        )

        # Right side of top row: Live Waveform + compact KeyTrk / Retrig toggle pills underneath
        tog_h = 26.0
        wave_y1 = by0 + top_h - tog_h - 4.0
        self._draw_osc_wave(mid_x + gap, by0, x1, wave_y1, oi, t_idx, accent)
        z_kt = self._get_zctrl(f"{{s}}_osc{oi}_keytrack")
        z_rt = self._get_zctrl(f"{{s}}_osc{oi}_retrigger")
        rx0 = mid_x + gap
        tw_half = (x1 - rx0 - 4.0) * 0.5
        if z_kt is not None:
            kt_on = zctrl_norm(z_kt) >= 0.5
            self.draw_pill(
                rx0, wave_y1 + 4.0, rx0 + tw_half, by0 + top_h,
                f"KeyTrk: {'ON' if kt_on else 'OFF'}", kt_on, accent, "toggle", {"zctrl": z_kt},
            )
        if z_rt is not None:
            rt_on = zctrl_norm(z_rt) >= 0.5
            self.draw_pill(
                rx0 + tw_half + 4.0, wave_y1 + 4.0, x1, by0 + top_h,
                f"Retrig: {'ON' if rt_on else 'OFF'}", rt_on, accent, "toggle", {"zctrl": z_rt},
            )

        # Bottom spacious 2x4 grid: 8 continuous oscillator params with real physical units
        gy0 = by0 + top_h + gap
        pitch_act = self.active_page_title == f"Osc: O{oi} Pitch"
        extra_act = self.active_page_title == f"Osc: O{oi} Extra"
        is_uni = t_idx in (0, 1, 2, 3, 4, 9, 10)
        p4_fmt = _fmt_sync if pnames[4] == "Sync" else _fmt_pct
        p6_fmt = _fmt_voices if (is_uni and pnames[6] == "Voices") else _fmt_pct
        items = [
            (self._get_zctrl(f"{{s}}_osc{oi}_param1"), pnames[1], 2 if shape_act else None, _fmt_pct, False),
            (self._get_zctrl(f"{{s}}_osc{oi}_param2"), pnames[2], 3 if shape_act else None, _fmt_pct, False),
            (self._get_zctrl(f"{{s}}_osc{oi}_octave"), "Octave", 0 if pitch_act else None, _fmt_octave, True),
            (self._get_zctrl(f"{{s}}_osc{oi}_pitch"), "Pitch", 1 if pitch_act else None, _fmt_semitones, True),
            (self._get_zctrl(f"{{s}}_osc{oi}_param5"), pnames[5], 2 if pitch_act else None, _fmt_pct, False),
            (self._get_zctrl(f"{{s}}_osc{oi}_param6"), pnames[6], 3 if pitch_act else None, p6_fmt, False),
            (self._get_zctrl(f"{{s}}_osc{oi}_param3"), pnames[3], 0 if extra_act else None, _fmt_pct, False),
            (self._get_zctrl(f"{{s}}_osc{oi}_param4"), pnames[4], 1 if extra_act else None, p4_fmt, False),
        ]
        items = [(z, l, e, fm, bp) for z, l, e, fm, bp in items if z is not None]
        cols = 2
        rows = max(1, (len(items) + 1) // 2)
        cw = (x1 - x0 - gap) * 0.5
        ch = (y1 - gy0 - 5.0 * (rows - 1)) / float(rows)
        for pos, (z, lbl, eidx, fm, is_bp) in enumerate(items):
            r, ci = divmod(pos, cols)
            cx0 = x0 + ci * (cw + gap)
            cy0 = gy0 + r * (ch + 5.0)
            if is_bp:
                self.draw_bipolar_slider(cx0, cy0, cx0 + cw, cy0 + ch, z, label=lbl, accent=accent, enc_idx=eidx, fmt=fm)
            else:
                self.draw_slider(cx0, cy0, cx0 + cw, cy0 + ch, z, label=lbl, accent=accent, enc_idx=eidx, fmt=fm)

    def _draw_osc_wave(self, x0, y0, x1, y1, oi, t_idx, accent):
        c = self.widget_canvas
        c.create_rectangle(x0, y0, x1, y1, fill=self.pal["lcd"], outline=self.pal["border"], width=1)
        mid_y = (y0 + y1) * 0.5
        c.create_line(x0 + 2, mid_y, x1 - 2, mid_y, fill=self.pal["grid"], width=1)
        for i in (1, 2, 3):
            gx = x0 + (x1 - x0) * i / 4.0
            c.create_line(gx, y0 + 2, gx, y1 - 2, fill=self.pal["grid"], width=1)

        p0 = zctrl_norm(self._get_zctrl(f"{{s}}_osc{oi}_param0"))
        p1 = zctrl_norm(self._get_zctrl(f"{{s}}_osc{oi}_param1"))
        p2 = zctrl_norm(self._get_zctrl(f"{{s}}_osc{oi}_param2"))

        pad_x, pad_y = 10.0, 12.0
        w = max(20.0, (x1 - x0) - 2 * pad_x)
        amp = max(10.0, (y1 - y0) * 0.5 - pad_y)
        n_pts = 64
        pts = []
        for i in range(n_pts + 1):
            t = i / float(n_pts)
            ph = t * 2.0 * math.pi * 2.0
            if t_idx == 0:
                saw = 1.0 - 2.0 * ((t * 2.0) % 1.0)
                pw = 0.15 + 0.7 * p1
                sqr = 1.0 if ((t * 2.0) % 1.0) < pw else -1.0
                y = saw * (1.0 - p0) + sqr * p0
            elif t_idx == 1:
                saw = 1.0 - 2.0 * ((t * 2.0) % 1.0)
                sqr = 1.0 if ((t * 2.0) % 1.0) < 0.5 else -1.0
                tri = 1.0 - 4.0 * abs(((t * 2.0) % 1.0) - 0.5)
                y = (saw * p0 + sqr * p1 + tri * p2) / max(0.6, p0 + p1 + p2)
            elif t_idx in (4, 5, 6):
                mod_idx = (p0 + p1) * 2.5
                ratio = 1.0 + round(p2 * 3.0)
                y = math.sin(ph + mod_idx * math.sin(ph * ratio))
            elif t_idx in (9, 10):
                step = int(t * (8 + int(p0 * 16)))
                y = math.sin(step * 12.9898) * 43758.5453
                y = (y - math.floor(y)) * 2.0 - 1.0
            else:
                y = (
                    0.65 * math.sin(ph + p0 * 2.0 * math.sin(ph))
                    + 0.35 * math.sin(ph * (2.0 + p1 * 3.0) + p2 * math.pi)
                )
            y = max(-1.0, min(1.0, y))
            pts.extend([x0 + pad_x + t * w, mid_y - y * amp])

        poly = [x0 + pad_x, mid_y] + pts + [x0 + pad_x + w, mid_y]
        c.create_polygon(*poly, fill=mix_hex(accent, self.pal["lcd"], 0.78), outline="")
        c.create_line(*pts, fill=accent, width=2.2)

    # ------------------------------------------------------------------
    # Filter Tab
    # ------------------------------------------------------------------

    def _draw_flt_section(self, x0, y0, x1, y1, accent, sub_h, gap, sec):
        """Filter section: Filter 1 | Filter 2 | Route & HP/FB (8 controls at once)."""
        is_f1 = self.active_page_title == "Flt: F1"
        is_f2 = self.active_page_title == "Flt: F2"
        is_rt = not (is_f1 or is_f2)
        bar_items = [
            ("Filter 1", is_f1, "Flt: F1"),
            ("Filter 2", is_f2, "Flt: F2"),
            ("Route / HP / FB", is_rt, "Flt: Route"),
        ]
        self._draw_group_bar(x0, y0, x1, y0 + sub_h, accent, bar_items)
        by0 = y0 + sub_h + gap
        if is_f1:
            self._draw_filter_body(x0, by0, x1, y1, accent, 1)
        elif is_f2:
            self._draw_filter_body(x0, by0, x1, y1, accent, 2)
        else:
            subs = [self._subpage_by_title(sec, "Flt: Route"), self._subpage_by_title(sec, "Flt: HP/FB")]
            self.draw_multi_quad_grid(x0, by0, x1, y1, subs, accent=accent, cols=2)

    def _draw_filter_body(self, x0, y0, x1, y1, accent, fi):
        c = self.widget_canvas
        gap = 6
        mid_x = x0 + (x1 - x0) * 0.54

        nav_h = 38
        btn_w = 42
        z_ft = self._get_zctrl(f"{{s}}_filter{fi}_type")
        f_idx = _enum_idx(z_ft, len(FILTER_TYPES))
        f_name = FILTER_TYPES[f_idx]
        self.draw_pill(x0, y0, x0 + btn_w, y0 + nav_h, "◀", False, accent, "flt_type_step", (fi, -1))
        self.draw_pill(mid_x - btn_w, y0, mid_x, y0 + nav_h, "▶", False, accent, "flt_type_step", (fi, 1))
        self.draw_rounded_rect(
            x0 + btn_w + 4, y0, mid_x - btn_w - 4, y0 + nav_h,
            radius=9.0, fill=self.pal["panel"], outline=self.pal["border"], width=1,
        )
        flt_txt = f"F{fi}: {f_name} ▾"
        c.create_text(
            (x0 + mid_x) * 0.5, y0 + nav_h * 0.5,
            text=flt_txt,
            fill=accent,
            font=self.fit_font(flt_txt, mid_x - x0 - 2 * btn_w - 14, 12, bold=True),
        )
        self.add_hitbox(x0 + btn_w + 4, y0, mid_x - btn_w - 4, y0 + nav_h, "flt_type_pick", fi)

        z_cut = self._get_zctrl(f"{{s}}_filter{fi}_cutoff")
        z_res = self._get_zctrl(f"{{s}}_filter{fi}_resonance")
        self.draw_filter_curve(
            x0, y0 + nav_h + 6, mid_x, y1,
            z_cut, z_res,
            mode=_filter_curve_mode(f_name),
            label_cut="Cutoff",
            label_res="Res",
            accent=accent,
            fmt_cut=_fmt_surge_cutoff,
            fmt_res=_fmt_pct,
        )

        rx0 = mid_x + gap
        z_sub = self._get_zctrl(f"{{s}}_filter{fi}_subtype")
        n_rows = 3 if z_sub is not None else 2
        rh = (y1 - y0 - gap * (n_rows - 1)) / float(n_rows)
        self.draw_bipolar_slider(
            rx0, y0, x1, y0 + rh,
            self._get_zctrl(f"{{s}}_filter{fi}_envmod"),
            label=f"F{fi} EnvMod", accent=accent, enc_idx=2, fmt=_fmt_bipolar_pct,
        )
        self.draw_slider(
            rx0, y0 + rh + gap, x1, y0 + 2 * rh + gap,
            self._get_zctrl(f"{{s}}_filter{fi}_keytrack"),
            label=f"F{fi} KeyTrk", accent=accent, enc_idx=3, fmt=_fmt_pct,
        )
        if z_sub is not None:
            self.draw_auto_control(
                rx0, y0 + 2 * (rh + gap), x1, y1,
                z_sub, accent=accent, enc_idx=None,
            )

    # ------------------------------------------------------------------
    # Envelope Tab (Dual Amp + Flt EG side-by-side like real Surge XT)
    # ------------------------------------------------------------------

    def _draw_single_adsr_panel(self, x0, y0, x1, y1, env_num, title, accent, is_active):
        c = self.widget_canvas
        gap = 4.0
        gy1 = y0 + max(58.0, (y1 - y0) * 0.33)
        c.create_rectangle(
            x0, y0, x1, gy1,
            fill=self.pal["lcd"],
            outline=accent if is_active else self.pal["border"],
            width=1.5 if is_active else 1,
        )
        c.create_text(
            x0 + 8, y0 + 11, text=title,
            fill=accent if is_active else self.pal["text_sub"],
            anchor="w", font=self.fit_font(title, (x1 - x0) * 0.6, 10, bold=True),
        )
        z_a = self._get_zctrl(f"{{s}}_env{env_num}_attack")
        z_d = self._get_zctrl(f"{{s}}_env{env_num}_decay")
        z_s = self._get_zctrl(f"{{s}}_env{env_num}_sustain")
        z_r = self._get_zctrl(f"{{s}}_env{env_num}_release")
        atk, dec, sus, rel = zctrl_norm(z_a), zctrl_norm(z_d), zctrl_norm(z_s), zctrl_norm(z_r)

        pad_x, pad_y = 10.0, 8.0
        base_y = gy1 - pad_y
        top_y = y0 + 20.0
        inner_h = max(12.0, base_y - top_y)
        inner_w = max(20.0, (x1 - x0) - 2 * pad_x)
        w_a = inner_w * (0.08 + 0.24 * atk)
        w_d = inner_w * (0.08 + 0.24 * dec)
        w_r = inner_w * (0.08 + 0.24 * rel)
        w_s = max(inner_w * 0.14, inner_w - w_a - w_d - w_r)
        sc = inner_w / max(1.0, w_a + w_d + w_s + w_r)
        x_st = x0 + pad_x
        x_a = x_st + w_a * sc
        x_d = x_a + w_d * sc
        x_s = x_d + w_s * sc
        x_r = x_s + w_r * sc
        y_sus = base_y - sus * inner_h
        pts = [x_st, base_y, x_a, top_y, x_d, y_sus, x_s, y_sus, x_r, base_y]
        poly = [x_st, base_y] + pts + [x_r, base_y]
        c.create_polygon(*poly, fill=mix_hex(accent, self.pal["lcd"], 0.78), outline="")
        c.create_line(*pts, fill=accent, width=2.0)

        # 4 vertical A D S R faders below the curve
        fy0 = gy1 + gap
        ctrls = [("A", z_a), ("D", z_d), ("S", z_s), ("R", z_r)]
        fw = (x1 - x0 - gap * 3) / 4.0
        for i, (lbl, z) in enumerate(ctrls):
            if z is None:
                continue
            fx0 = x0 + i * (fw + gap)
            self.draw_vfader(
                fx0, fy0, fx0 + fw, y1, z,
                label=lbl, accent=accent, enc_idx=i if is_active else None,
            )

    def _draw_env_body(self, x0, y0, x1, y1, accent, sub_h, gap, sec):
        is_shape = "Shape" in self.active_page_title
        bar_items = [
            ("Amp + Filter ADSR", not is_shape, "Env: Amp ADSR"),
            ("Amp + Filter Shapes", is_shape, "Env: Amp Shape"),
        ]
        self._draw_group_bar(x0, y0, x1, y0 + sub_h, accent, bar_items)
        by0 = y0 + sub_h + gap
        if is_shape:
            subs = [self._subpage_by_title(sec, "Env: Amp Shape"), self._subpage_by_title(sec, "Env: Flt Shape")]
            self.draw_multi_quad_grid(x0, by0, x1, y1, subs, accent=accent, cols=2)
            return
        hw = (x1 - x0 - gap) * 0.5
        amp_act = self.active_page_title == "Env: Amp ADSR"
        flt_act = self.active_page_title == "Env: Flt ADSR"
        self._draw_single_adsr_panel(x0, by0, x0 + hw, y1, 1, "AMP EG", accent, amp_act)
        self._draw_single_adsr_panel(x0 + hw + gap, by0, x1, y1, 2, "FILTER EG", accent, flt_act)

    # ------------------------------------------------------------------
    # LFO & SLFO Tabs (Voice LFO 1..6 & Scene LFO 1..6)
    # ------------------------------------------------------------------

    def _draw_surge_lfo_icon(self, x0, y0, x1, y1, idx, color):
        """Draw crisp Surge XT vector icon for each of the 10 LFO shapes."""
        c = self.widget_canvas
        w = max(8.0, x1 - x0)
        h = max(8.0, y1 - y0)
        ym = (y0 + y1) * 0.5
        if idx == 0:  # Sine
            pts = []
            for k in range(17):
                t = k / 16.0
                pts.extend([x0 + t * w, ym - math.sin(t * 2.0 * math.pi) * (h * 0.44)])
            c.create_line(*pts, fill=color, width=1.8)
        elif idx == 1:  # Tri
            pts = [x0, ym, x0 + w * 0.25, y0 + h * 0.08, x0 + w * 0.75, y1 - h * 0.08, x1, ym]
            c.create_line(*pts, fill=color, width=1.8)
        elif idx == 2:  # Square
            yt, yb = y0 + h * 0.12, y1 - h * 0.12
            xm = x0 + w * 0.5
            pts = [x0, ym, x0, yt, xm, yt, xm, yb, x1, yb, x1, ym]
            c.create_line(*pts, fill=color, width=1.8)
        elif idx == 3:  # Saw
            yt, yb = y0 + h * 0.12, y1 - h * 0.12
            pts = [x0, yb, x0 + w * 0.5, yt, x0 + w * 0.5, yb, x1, yt]
            c.create_line(*pts, fill=color, width=1.8)
        elif idx == 4:  # Noise
            ys = (0.5, 0.15, 0.85, 0.22, 0.78, 0.10, 0.90, 0.30, 0.72, 0.20, 0.55)
            pts = []
            for k, yf in enumerate(ys):
                pts.extend([x0 + w * (k / (len(ys) - 1)), y0 + h * yf])
            c.create_line(*pts, fill=color, width=1.6)
        elif idx == 5:  # S&H
            lvls = (0.72, 0.22, 0.58, 0.18, 0.80)
            sw = w / len(lvls)
            pts = []
            for k, lf in enumerate(lvls):
                yy = y0 + h * lf
                pts.extend([x0 + k * sw, yy, x0 + (k + 1) * sw, yy])
            c.create_line(*pts, fill=color, width=1.8)
        elif idx == 6:  # Env
            yt, yb = y0 + h * 0.12, y1 - h * 0.12
            ys = y0 + h * 0.45
            pts = [x0, yb, x0 + w * 0.22, yt, x0 + w * 0.48, ys, x0 + w * 0.78, ys, x1, yb]
            c.create_line(*pts, fill=color, width=1.8)
        elif idx == 7:  # Step (4 vertical step bars)
            bars = (0.35, 0.82, 0.55, 0.92)
            gap = 2.0
            bw = (w - gap * (len(bars) - 1)) / len(bars)
            yb = y1 - h * 0.08
            for k, bf in enumerate(bars):
                bx0 = x0 + k * (bw + gap)
                by0 = yb - (h * 0.84) * bf
                c.create_rectangle(bx0, by0, bx0 + bw, yb, fill=color, outline="")
        elif idx == 8:  # MSEG (piecewise curve with node dots)
            nodes = [(0.0, 0.82), (0.28, 0.18), (0.62, 0.55), (0.82, 0.24), (1.0, 0.82)]
            pts = []
            for nx, ny in nodes:
                pts.extend([x0 + nx * w, y0 + ny * h])
            c.create_line(*pts, fill=color, width=1.6)
            for nx, ny in nodes[1:-1]:
                px, py = x0 + nx * w, y0 + ny * h
                c.create_oval(px - 2, py - 2, px + 2, py + 2, fill=color, outline="")
        else:  # Formula (f=ax+b)
            c.create_text(
                (x0 + x1) * 0.5, ym, text="f(x)", fill=color,
                font=self.fit_font("f(x)", max(14, w), 11, bold=True),
            )

    def _draw_lfo_body(self, x0, y0, x1, y1, accent, sub_h, gap, sec_name, base_idx, tag_pfx, cur_local):
        banks = ("Wave", "Trig", "Env")
        cur_bank = "Wave"
        for b in banks:
            if self.active_page_title.endswith(f" {b}"):
                cur_bank = b
                break
        left_items = [(f"{tag_pfx}{i + 1}", i == cur_local, f"{sec_name}: {tag_pfx}{i + 1} {cur_bank}") for i in range(6)]
        right_items = [(b, b == cur_bank, f"{sec_name}: {tag_pfx}{cur_local + 1} {b}") for b in banks]
        self._draw_segmented_pair_bar(x0, y0, x1, y0 + sub_h, accent, left_items, right_items, right_frac=0.38)

        by0 = y0 + sub_h + gap
        if cur_bank != "Wave":
            self.draw_control_grid(x0, by0, x1, y1, accent=accent)
            return

        c = self.widget_canvas
        lfo_global = base_idx + cur_local
        z_sh = self._get_zctrl(f"{{s}}_lfo{lfo_global}_shape")
        cur_sh = _enum_idx(z_sh, len(LFO_SHAPES))
        top_h = max(104.0, (y1 - by0) * 0.48)

        self._draw_surge_card(x0, by0, x1, by0 + top_h, active=True, accent=accent)
        pad = 10
        lbl_txt = f"{'Scene LFO' if base_idx >= 6 else 'Voice LFO'} {cur_local + 1} Shape"
        c.create_text(
            x0 + pad, by0 + 14, text=lbl_txt, fill=self.pal["text"],
            anchor="w", font=self.fit_font(lbl_txt, (x1 - x0) * 0.55, 11, bold=True),
        )
        self._draw_lcd_value(x1 - pad, by0 + 14, LFO_SHAPES[cur_sh], 110.0, 11, accent)

        # Authentic Surge XT 5x2 LFO waveform icon grid (blue active tile + white icon)
        cols, rows = 5, 2
        bgap = 5
        gx0, gy0 = x0 + pad, by0 + 28
        gx1, gy1 = x1 - pad, by0 + top_h - 6
        bw = (gx1 - gx0 - bgap * (cols - 1)) / float(cols)
        bh = (gy1 - gy0 - bgap * (rows - 1)) / float(rows)
        for i in range(len(LFO_SHAPES)):
            r, col_i = divmod(i, cols)
            bx0 = gx0 + col_i * (bw + bgap)
            iy0 = gy0 + r * (bh + bgap)
            bx1 = bx0 + bw
            iy1 = iy0 + bh
            sel = (i == cur_sh)
            c.create_rectangle(
                bx0, iy0, bx1, iy1,
                fill=accent if sel else "#181a1d",
                outline=self.pal["accent_hi"] if sel else self.pal["border"],
                width=1.5 if sel else 1,
            )
            icon_col = "#11161f" if sel else self.pal["text_sub"]
            ipad_x = max(8.0, bw * 0.22)
            ipad_y = max(4.0, bh * 0.18)
            self._draw_surge_lfo_icon(bx0 + ipad_x, iy0 + ipad_y, bx1 - ipad_x, iy1 - ipad_y, i, icon_col)
            self.add_hitbox(bx0, iy0, bx1, iy1, "lfo_shape_set", (lfo_global, i))

        r2_y0 = by0 + top_h + gap
        hw = (x1 - x0 - gap) * 0.5
        rh = (y1 - r2_y0 - gap) * 0.5
        self.draw_slider(
            x0, r2_y0, x0 + hw, r2_y0 + rh,
            self._get_zctrl(f"{{s}}_lfo{lfo_global}_rate"),
            label=f"{tag_pfx}{cur_local + 1} Rate", accent=accent, enc_idx=1,
        )
        self.draw_slider(
            x0 + hw + gap, r2_y0, x1, r2_y0 + rh,
            self._get_zctrl(f"{{s}}_lfo{lfo_global}_magnitude"),
            label=f"{tag_pfx}{cur_local + 1} Depth", accent=accent, enc_idx=2, fmt=_fmt_pct,
        )
        self.draw_bipolar_slider(
            x0, r2_y0 + rh + gap, x1, y1,
            self._get_zctrl(f"{{s}}_lfo{lfo_global}_deform"),
            label=f"{tag_pfx}{cur_local + 1} Deform", accent=accent, enc_idx=3, fmt=_fmt_bipolar_pct,
        )

    # ------------------------------------------------------------------
    # FX Tab (All 12 slots + ALL active params on one dense screen)
    # ------------------------------------------------------------------

    def _draw_fx_body(self, x0, y0, x1, y1, accent, sub_h, gap, sec):
        c = self.widget_canvas
        slots = self._fx_slots()
        cur_idx = min(self.fx_slot_idx, len(slots) - 1)
        cur_lbl, cur_key = slots[cur_idx]

        bar_items = [(sl, i == cur_idx, f"FX: {sl} P1-4") for i, (sl, _) in enumerate(slots)]
        self._draw_group_bar(x0, y0, x1, y0 + sub_h, accent, bar_items)

        # FX Type Stepper Header
        self._sync_fx_short_names(cur_key, cur_lbl)
        ny0 = y0 + sub_h + gap
        nav_h = 34
        btn_w = 46
        z_t = self._get_zctrl(f"{cur_key}_type")
        fxt_idx = _enum_idx(z_t, len(FX_TYPES))
        fxt_name = FX_TYPES[fxt_idx]
        self.draw_pill(x0, ny0, x0 + btn_w, ny0 + nav_h, "◀", False, accent, "fx_type_step", (cur_key, -1))
        self.draw_pill(x1 - btn_w, ny0, x1, ny0 + nav_h, "▶", False, accent, "fx_type_step", (cur_key, 1))
        self.draw_rounded_rect(
            x0 + btn_w + 4, ny0, x1 - btn_w - 4, ny0 + nav_h,
            radius=9.0, fill=self.pal["panel"], outline=self.pal["border"], width=1,
        )
        fx_txt = f"FX {cur_lbl}: {fxt_name} ▾"
        c.create_text(
            (x0 + x1) * 0.5, ny0 + nav_h * 0.5,
            text=fx_txt,
            fill=accent if fxt_idx > 0 else self.pal["dim"],
            font=self.fit_font(fx_txt, x1 - x0 - 2 * btn_w - 16, 12, bold=True),
        )
        self.add_hitbox(x0 + btn_w + 4, ny0, x1 - btn_w - 4, ny0 + nav_h, "fx_type_pick", (cur_key, cur_lbl))

        # Render ALL active parameters (up to 12) in a crisp 2-column compact grid
        pnames = self._fx_param_names(cur_key)
        gy0 = ny0 + nav_h + gap
        entries = []
        for bank_i, bname in enumerate(("P1-4", "P5-8", "P9-12")):
            sub = self._subpage_by_title(sec, f"FX: {cur_lbl} {bname}")
            if sub is None:
                continue
            is_act = (sub.title == self.active_page_title)
            for idx, z in enumerate(sub.controls):
                p_i = bank_i * 4 + idx
                pname = pnames[p_i] if p_i < len(pnames) and pnames[p_i] != "—" else f"Param {p_i + 1}"
                entries.append((z, pname, idx if is_act else None))
        if not entries:
            return
        cols = 2
        rows = max(1, (len(entries) + 1) // 2)
        hw = (x1 - x0 - gap) * 0.5
        rh = (y1 - gy0 - 4.0 * (rows - 1)) / float(rows)
        for pos, (z, pname, eidx) in enumerate(entries):
            r, col = divmod(pos, cols)
            cx0 = x0 + col * (hw + gap)
            cy0 = gy0 + r * (rh + 4.0)
            self.draw_slider(cx0, cy0, cx0 + hw, cy0 + rh, z, label=pname, accent=accent, enc_idx=eidx)

    # ------------------------------------------------------------------
    # Mix Tab (6-channel Surge Console with M/S pills + dense sub-views)
    # ------------------------------------------------------------------

    def _draw_mix_body(self, x0, y0, x1, y1, accent, sub_h, gap, sec):
        groups = [
            ("Channels", ("Mix: Osc", "Mix: Mute", "Mix: Solo", "Mix: Ring M/S")),
            ("Sends & Ret", ("Mix: Sends", "Mix: FX Ret")),
            ("Master / FM", ("Mix: Master", "Mix: FM/Ring", "Mix: Tone")),
            ("Flt Route", ("Mix: Route",)),
        ]
        cur_g = 0
        for gi, (_, titles) in enumerate(groups):
            if self.active_page_title in titles:
                cur_g = gi
                break
        bar_items = [(lbl, gi == cur_g, titles[0]) for gi, (lbl, titles) in enumerate(groups)]
        self._draw_group_bar(x0, y0, x1, y0 + sub_h, accent, bar_items)
        by0 = y0 + sub_h + gap

        if cur_g == 0:
            # 6 vertical channel faders (Osc 1-3, Noise, Ring 1x2, Ring 2x3) + M/S buttons on top
            chans = [
                ("Osc 1", "{s}_level_o1", "{s}_mute_o1", "{s}_solo_o1", 0),
                ("Osc 2", "{s}_level_o2", "{s}_mute_o2", "{s}_solo_o2", 1),
                ("Osc 3", "{s}_level_o3", "{s}_mute_o3", "{s}_solo_o3", 2),
                ("Noise", "{s}_level_noise", "{s}_mute_noise", "{s}_solo_noise", 3),
                ("1x2", "{s}_level_ring12", "{s}_mute_ring12", "{s}_solo_ring12", None),
                ("2x3", "{s}_level_ring23", "{s}_mute_ring23", "{s}_solo_ring23", None),
            ]
            osc_act = self.active_page_title == "Mix: Osc"
            fw = (x1 - x0 - gap * (len(chans) - 1)) / float(len(chans))
            ms_h = 26.0
            for i, (lbl, lk, mk, sk, eidx) in enumerate(chans):
                fx0 = x0 + i * (fw + gap)
                fx1 = fx0 + fw
                zm = self._get_zctrl(mk)
                zs = self._get_zctrl(sk)
                mw = (fw - 3.0) * 0.5
                if zm is not None:
                    m_on = zctrl_norm(zm) >= 0.5
                    self.draw_pill(fx0, by0, fx0 + mw, by0 + ms_h, "M", m_on, self.pal["error"], "toggle", {"zctrl": zm})
                if zs is not None:
                    s_on = zctrl_norm(zs) >= 0.5
                    self.draw_pill(fx0 + mw + 3.0, by0, fx1, by0 + ms_h, "S", s_on, accent, "toggle", {"zctrl": zs})
                zl = self._get_zctrl(lk)
                if zl is not None:
                    col = self.pal["signal"] if i >= 4 else accent
                    self.draw_vfader(
                        fx0, by0 + ms_h + 4.0, fx1, y1, zl,
                        label=lbl, accent=col, enc_idx=eidx if osc_act else None,
                    )
        elif cur_g == 1:
            subs = [self._subpage_by_title(sec, "Mix: Sends"), self._subpage_by_title(sec, "Mix: FX Ret")]
            self.draw_multi_quad_grid(x0, by0, x1, y1, subs, accent=accent, cols=2)
        elif cur_g == 2:
            subs = [self._subpage_by_title(sec, "Mix: Master"), self._subpage_by_title(sec, "Mix: FM/Ring")]
            self.draw_multi_quad_grid(x0, by0, x1, y1, subs, accent=accent, cols=2)
        else:
            subs = [self._subpage_by_title(sec, "Mix: Route"), self._subpage_by_title(sec, "Mix: Tone")]
            self.draw_multi_quad_grid(x0, by0, x1, y1, subs, accent=accent, cols=2)
