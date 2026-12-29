# Pastel

A vocal plugin you paint on. Record a take, pick a colour, drag it across the
waveform — that stretch of the voice now runs that effect. Paint several
colours over one take and they layer.

Built with JUCE 8 as one CMake project: **AU** (Logic Pro), **VST3**, and a
**Standalone** app.

---

## What's in it

**Six effects**, each with six knobs of its own:

| Colour | Effect | What it does |
|---|---|---|
| pink | **Chop** | rhythmic gate on the host grid, with swing |
| teal | **Stutter** | retriggers a slice; can accelerate into a roll |
| blue | **Reverse** | plays the region backwards, whole or in pieces |
| orange | **TapeStop** | playback rate falls to zero, level and treble with it |
| purple | **Harmony** | two scale-locked voices under the lead |
| light blue | **Wash** | reverb that blooms across the region |

Regions are stored in quarter notes from the start of the capture window, so
they stay locked to the bar when the host tempo changes.

---

## Building

### macOS — the AU for Logic

Audio Units can only be built on macOS. You need Xcode (not just the command
line tools) and CMake.

```bash
git clone <this repo> && cd The-tur

cmake -B build -G Xcode
cmake --build build --config Release
```

JUCE 8.0.4 is fetched automatically the first time. The results land in:

```
build/Pastel_artefacts/Release/AU/Pastel.component
build/Pastel_artefacts/Release/VST3/Pastel.vst3
build/Pastel_artefacts/Release/Standalone/Pastel.app
```

Install the AU and let Logic find it:

```bash
cp -R build/Pastel_artefacts/Release/AU/Pastel.component ~/Library/Audio/Plug-Ins/Components/
killall -9 AudioComponentRegistrar 2>/dev/null
auval -v aufx Pst1 Pstl
```

`auval` must pass before Logic will load the plugin. Logic rescans on launch;
if it doesn't appear, reset the plugin cache in
*Logic Pro → Settings → Plug-in Manager*.

To build only for your own Mac (faster, Apple Silicon only):

```bash
cmake -B build -G Xcode -DCMAKE_OSX_ARCHITECTURES=arm64
```

### Linux — VST3 and Standalone

```bash
sudo apt-get install -y libasound2-dev libjack-jackd2-dev libfreetype-dev \
  libfontconfig1-dev libx11-dev libxcomposite-dev libxcursor-dev libxext-dev \
  libxinerama-dev libxrandr-dev libxrender-dev libglu1-mesa-dev mesa-common-dev

cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build --target Pastel_VST3 Pastel_Standalone
```

If you already have a JUCE checkout, point at it instead of downloading:

```bash
cmake -B build -DFETCHCONTENT_SOURCE_DIR_JUCE=/path/to/JUCE
```

---

## Testing the audio path

Compiling proves nothing about the sound. `PastelOfflineRender` runs the
plugin with a fake host playhead, paints one region per effect, and reports
whether the output actually changed and stayed finite:

```bash
cmake --build build --target PastelOfflineRender
./build/PastelOfflineRender_artefacts/Release/PastelOfflineRender
```

It also checks that a take with nothing painted on it comes out bit-identical.

---

## Using it

1. Put Pastel on a vocal track.
2. **Capture** is armed by default. Roll the transport — the window fills with
   what comes through.
3. Click a colour in the left rail. Drag across the waveform. That becomes a
   region.
4. The six knobs at the bottom belong to the selected region, not to the
   plugin, so two Chop regions can have different rates.
5. Right-click or alt-click a region to delete it. Double-click a colour to
   repaint the selected region in it.

Strokes snap to sixteenth notes.

---

## Layout

```
Source/
  PluginProcessor.*        the AudioProcessor: playhead, capture, state
  PluginEditor.*           window layout
  dsp/
    Region.h               a painted stretch: bounds, effect, six params
    CaptureBuffer.*        bar-locked ring buffer, addressed in quarter notes
    RegionList.*           edited on the message thread, read lock-free in audio
    PaintEngine.*          finds the regions a block crosses, dispatches them
    effects/               one file per effect, all behind EffectBase
  ui/
    InkLookAndFeel.*       paper, stamped edges, brush strokes, grain
    InkWidgets.*           InkButton (a stamp), BrushKnob (a painted arc)
    RegionRenderer.*       per-effect visual grammar on the canvas
    PaintCanvas.*          the paper: waveform, regions, painting
    PaletteRail.*          the colours
    Inspector.*            the selected region's knobs
    TransportBar.*         capture and clear
Tests/
  OfflineRender.cpp        headless audio-path check
```

### Why the UI is drawn, not styled

Nothing in the interface is an image. The stamped button edges come from a
seeded jitter walk around a rectangle, the knob arcs are tapered brush strokes
built as paths, and the paper has real speckle. Everything is procedural, so
it stays sharp at any window size and on any display.

Each effect also draws itself differently on the canvas: Chop is physically cut
into slices, Reverse runs backwards under chevrons, TapeStop sags and stretches,
Harmony stacks ghost copies, Wash has no edges at all. You can tell what a
region does without reading its label.

---

## Not done yet

- The other eight effects from the original sketch (Throw, Drop, Choir, Robot,
  Whisper, Shift, High, Mute).
- Audition button is wired up but inert.
- No drag-to-DAW export yet.
- Harmony uses a delay-line pitch shifter. It sits well under a lead vocal on
  short phrases; it is not a formant-correct shifter and will not survive being
  soloed on a long held note.
