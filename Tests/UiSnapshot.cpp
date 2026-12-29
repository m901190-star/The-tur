/*  Renders the real plugin editor to a PNG.

    A screenshot taken from a host under a virtual display is at the mercy
    of that host's window handling, and it has no audio, so the display is
    empty. This builds the editor in process, feeds the capture buffer a
    take through the normal audio path, paints one region per effect, and
    renders the component straight to an image. What comes out is what the
    plugin actually draws.
*/
#include "../Source/PluginEditor.h"
#include "../Source/dsp/effects/EffectFactory.h"
#include <cstdio>

using namespace pastel;

namespace
{

constexpr double sampleRate = 48000.0;
constexpr int    blockSize  = 512;
constexpr double bpm        = 120.0;

class FakePlayHead : public juce::AudioPlayHead
{
public:
    double ppq = 0.0;
    juce::Optional<PositionInfo> getPosition() const override
    {
        PositionInfo info;
        info.setBpm (bpm);
        info.setPpqPosition (ppq);
        info.setIsPlaying (true);
        info.setTimeSignature (juce::AudioPlayHead::TimeSignature { 4, 4 });
        return info;
    }
};

/** A voice-ish take: a sawtooth under a syllable envelope and a slow phrase
    shape, so the display has something with real structure on it. */
float take (double ppqPos)
{
    const double t = ppqPos * (60.0 / bpm);
    const double carrier  = std::fmod (t * 170.0, 1.0) * 2.0 - 1.0;
    const double syllable = std::pow (std::abs (std::sin (t * 4.4)), 1.6);
    const double phrase   = 0.60 + 0.40 * std::sin (t * 0.42 + 0.6);
    return (float) (carrier * syllable * phrase * 0.62);
}

} // namespace

int main (int argc, char** argv)
{
    const juce::String outPath = argc > 1 ? argv[1] : "pastel-ui.png";
    const int scale = argc > 2 ? juce::jmax (1, atoi (argv[2])) : 2;

    juce::ScopedJuceInitialiser_GUI juceInit;

    PastelProcessor proc;
    proc.setPlayConfigDetails (2, 2, sampleRate, blockSize);
    proc.prepareToPlay (sampleRate, blockSize);
    proc.setCapturing (true);

    // record a take through the plugin's own audio path
    FakePlayHead playHead;
    proc.setPlayHead (&playHead);

    juce::AudioBuffer<float> buffer (2, blockSize);
    juce::MidiBuffer midi;

    const double window     = proc.getWindowPpq();
    const double ppqPerSamp = bpm / (60.0 * sampleRate);
    const int    blocks     = (int) std::ceil (window / (ppqPerSamp * blockSize));

    for (int b = 0; b < blocks; ++b)
    {
        for (int n = 0; n < blockSize; ++n)
        {
            const float s = take (playHead.ppq + n * ppqPerSamp);
            buffer.setSample (0, n, s);
            buffer.setSample (1, n, s);
        }
        proc.processBlock (buffer, midi);
        playHead.ppq += blockSize * ppqPerSamp;
    }

    proc.setCapturing (false);

    // one region per effect, side by side across the take
    const int n = EffectFactory::getNumEffects();
    const double span = window / n;
    for (int i = 0; i < n; ++i)
    {
        const double a = std::round ((i * span + span * 0.10) * 4.0) / 4.0;
        const double b = std::round (((i + 1) * span - span * 0.10) * 4.0) / 4.0;
        const int id = proc.getRegions().add (i, a, b);
        if (i == 4) proc.setSelectedRegion (id);        // show a selected region too
    }
    proc.setSelectedEffect (4);

    std::unique_ptr<juce::AudioProcessorEditor> editor (proc.createEditor());
    if (editor == nullptr) { std::printf ("no editor\n"); return 1; }

    editor->setBounds (0, 0, 1180, 700);
    editor->resized();

    juce::Image image (juce::Image::ARGB, 1180 * scale, 700 * scale, true);
    {
        juce::Graphics g (image);
        g.addTransform (juce::AffineTransform::scale ((float) scale));
        editor->paintEntireComponent (g, true);
    }

    juce::File out (juce::File::getCurrentWorkingDirectory().getChildFile (outPath));
    out.deleteFile();
    juce::FileOutputStream stream (out);
    if (! stream.openedOk()) { std::printf ("cannot write %s\n", out.getFullPathName().toRawUTF8()); return 1; }

    juce::PNGImageFormat png;
    if (! png.writeImageToStream (image, stream)) { std::printf ("png write failed\n"); return 1; }

    std::printf ("wrote %s  (%d x %d)\n", out.getFullPathName().toRawUTF8(),
                 image.getWidth(), image.getHeight());
    return 0;
}
