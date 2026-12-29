# Pastel

A vocal plugin you paint effects onto.

Record a take, pick an effect, and drag across the waveform. That stretch of
the recording becomes a region running that effect, with its own six
parameters. Regions sit side by side across the take, each drawn in its own
colour and cut the way that effect cuts the voice.

Built with JUCE. One CMake project produces **AU** (for Logic Pro), **VST3**
and a **Standalone** app.

---

## The effects

| | Effect | What it does | The six knobs |
|---|---|---|---|
| 1 | **Chop** | Rhythmic gate | Rate · Depth · Gate · Swing · Smooth · Mix |
| 2 | **Stutter** | Retrigger | Slice · Accel · Decay · Sag · Fade · Mix |
| 3 | **Reverse** | Plays backwards | Speed · Pieces · Edges · Mix |
| 4 | **TapeStop** | Pitch halt | Curve · Rest · Damp · Fade · Mix |
| 5 | **Harmony** | Scale voices | Key · Scale · Voice 1 · Voice 2 · Spread · Mix |
| 6 | **Wash** | Reverb bloom | Size · Bloom · Damp · Width · Low cut · Mix |
| 7 | **Throw** | Delay toss | Time · Feedback · Duck · Tone · Width · Mix |
| 8 | **Drop** | Octave down | Amount · Tone · Weight · Lead · Mix |
| 9 | **Choir** | Ensemble | Size · Detune · Drift · Spread · Low cut · Mix |
| 10 | **Robot** | Formant freeze | Note · Metal · Formant · Gate · Mix |
| 11 | **Whisper** | Breath layer | Air · Width · Follow · Breath · Thin · Mix |
| 12 | **Shift** | Pitch bend | From · To · Curve · Hold · Mix |
| 13 | **High** | Telephone | Low cut · High cut · Honk · Drive · Mix |
| 14 | **Mute** | Silence | In · Out · Floor · Mix |

Rate, Slice and Time are tempo divisions, from a whole note down to a
thirty-second triplet. Everything runs against the host's playhead, so a
region stays on the same beat whatever the tempo.

---

## Building the AU for Logic (macOS)

The Audio Unit can only be compiled on macOS. Xcode's command line tools are
enough; a full Xcode install is not required.

```bash
git clone <this repo> && cd The-tur
./Scripts/build-au.sh
```

That configures, builds, installs and validates in one go. JUCE is fetched
the first time, which takes a few minutes.

The script installs the component only if `auval` passes, and removes it
again if it does not — **Logic caches a component that fails validation and
will not retry it**, so a broken build must never be left in place. On
failure it prints the `auval` output to send back.

By hand, if you would rather:

```bash
cmake -B build-mac -G Xcode
cmake --build build-mac --config Release --target Pastel_AU
cp -R build-mac/Pastel_artefacts/Release/AU/Pastel.component ~/Library/Audio/Plug-Ins/Components/
auval -v aufx Pst1 Pstl        # must print PASS before you open Logic
```

For the other formats, swap the target for `Pastel_VST3` or
`Pastel_Standalone`, or build everything with
`cmake --build build-mac --config Release`.

### Using it

1. Put Pastel on a vocal track as an insert.
2. Leave **Capture** armed and play the section. The take appears on the
   display, locked to the bar ruler.
3. Click an effect in the left column, then drag across the take. Painting
   snaps to sixteenths.
4. The six knobs under the display edit the selected region. With nothing
   selected they set what the next region will start from.
5. Drag a selected region's ends to move its edges. Right-click or
   alt-click a region to remove it. Double-click an effect in the column to
   change the selected region to it.

Pastel reads the host transport; it does not run its own. Nothing happens
with the sequencer stopped.

---

## Building on Linux

For development only — there is no AU here. The build needs:

```bash
sudo apt-get install -y build-essential cmake ninja-build pkg-config \
  libasound2-dev libfreetype6-dev libfontconfig1-dev libx11-dev \
  libxcomposite-dev libxcursor-dev libxext-dev libxinerama-dev \
  libxrandr-dev libxrender-dev
```

```bash
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

`webkit2gtk` and `gtk+-x11` are reported missing during configure. That is
harmless: `JUCE_WEB_BROWSER=0`.

---

## Testing without a host

Two console targets run the plugin headlessly, so neither compiling nor
eyeballing is the only evidence that it works.

**`PastelOfflineRender`** feeds a known signal through the real processor
with a fake playhead, paints one region per effect, and checks each one
changes the audio, stays finite, does not clip, and does not add more than
6 dB. It also checks an unpainted stretch comes out bit-identical.

```bash
./build/PastelOfflineRender_artefacts/Release/PastelOfflineRender
```

**`PastelUiSnapshot`** records a take through the audio path, paints one
region per effect, builds the real editor and renders it to a PNG. This is
what the UI actually draws, not a mockup.

```bash
./build/PastelUiSnapshot_artefacts/Release/PastelUiSnapshot out.png 2
```

Both need a display on Linux; run them under `xvfb-run -a`.

---

## Source layout

```
Source/
  PluginProcessor.*      host transport, capture, state
  PluginEditor.*         header and layout
  dsp/
    CaptureBuffer.*      bar-locked ring buffer, addressed in quarter notes
    Region.h             one painted region: bounds, effect, six parameters
    RegionList.*         edits on the message thread, lock-free snapshots for audio
    PaintEngine.*        works out which regions each block crosses
    effects/
      EffectBase.h       the context an effect gets, and the info table entry
      PitchShifter.h     the delay-line shifter Drop, Shift and Choir share
      EffectFactory.*    the palette; the order here is the saved effect id
      *Effect.*          the fourteen
  ui/
    Theme.*              colours and the panel primitives
    Widgets.*            the flat button and the ring knob
    RegionRenderer.*     how each effect draws itself on the take
    PaintCanvas.*        the display: waveform, regions, painting, playhead
    PaletteRail.*        the effect column, with hover previews
    Inspector.*          the six knobs
    TransportBar.*       capture and the host read-out
Tests/
  OfflineRender.cpp      the audio check
  UiSnapshot.cpp         the drawing check
Scripts/
  build-au.sh            macOS: build, validate, install
```

All three targets compile the same `PASTEL_SOURCES` list, set once near the
top of `CMakeLists.txt`, so a new source file cannot reach the plugin and
miss the tests.

### Why the UI is drawn, not styled

Every control is drawn in `juce::Graphics` rather than skinned from images.
A region is not a coloured box with a label: Chop is cut into slices,
Reverse runs backwards under chevrons, TapeStop sags and stretches as it
slows, Harmony and Choir stack ghost copies above the voice, Wash and Throw
have no edges and bleed past their bounds. You can read the take without
reading any text.

The colour sits on the voice itself, not behind it — the waveform inside a
region is drawn in that effect's colour, which is how Logic's own
display-led plugins work.

---

## Not done yet

- **The AU has never been built or validated.** It needs a Mac; that is the
  first thing to check.
- `Audition` is not implemented — there is no preview of a region without
  running the host.
- No drag-to-DAW export of the painted result.
- Harmony, Choir, Drop and Shift share a delay-line pitch shifter. It is not
  formant-correct and will show its grain on a long held note soloed at
  100% mix. It is fine on the short painted phrases it is meant for.
- No preset system beyond what the host saves with the session.
