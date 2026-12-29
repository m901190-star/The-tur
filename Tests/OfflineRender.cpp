/*  A console harness that runs the plugin without a host.

    It feeds a known signal through PastelProcessor with a fake playhead,
    paints one region per effect, and reports whether the output actually
    differs from the input and stays finite. Compiling is not evidence that
    the audio path works; this is.
*/
#include "../Source/PluginProcessor.h"
#include "../Source/dsp/effects/EffectFactory.h"
#include <cstdio>

using namespace pastel;

namespace
{

constexpr double sampleRate = 48000.0;
constexpr int    blockSize  = 256;
constexpr double bpm        = 120.0;

/** A playhead that rolls forward at a fixed tempo, like a host would. */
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

struct Stats
{
    double peak = 0.0, rms = 0.0, maxDelta = 0.0, dryPeak = 0.0;
    bool   finite = true;
    /** How much louder the effect made the take, in dB. */
    double gainDb() const
    {
        return dryPeak > 1.0e-6 ? 20.0 * std::log10 (peak / dryPeak) : 0.0;
    }
};

/** A voice-ish test signal: a sawtooth with a syllable envelope. */
float testSignal (double ppqPos)
{
    const double t = ppqPos * (60.0 / bpm);
    const double carrier = std::fmod (t * 180.0, 1.0) * 2.0 - 1.0;
    const double syllable = 0.5 + 0.5 * std::sin (t * 6.0);
    return (float) (carrier * syllable * 0.4);
}

Stats runEffect (int effectId, const char* label)
{
    PastelProcessor proc;
    proc.setPlayConfigDetails (2, 2, sampleRate, blockSize);
    proc.prepareToPlay (sampleRate, blockSize);
    proc.setCapturing (true);

    FakePlayHead playHead;
    proc.setPlayHead (&playHead);

    // Paint one region covering bars 3 and 4, with the effect's own defaults.
    const int id = proc.getRegions().add (effectId, 8.0, 16.0);
    const auto& info = EffectFactory::getInfo (effectId);
    for (int i = 0; i < numRegionParams; ++i)
        proc.getRegions().setParam (id, i, info.defaults[(size_t) i]);

    juce::AudioBuffer<float> buffer (2, blockSize);
    juce::MidiBuffer midi;

    const double ppqPerSample = bpm / (60.0 * sampleRate);
    Stats s;
    double sumSq = 0.0;
    int    counted = 0;

    // Run bars 1 to 6, so the region is entered and left with audio either side.
    const int totalBlocks = (int) (24.0 / (ppqPerSample * blockSize));

    for (int b = 0; b < totalBlocks; ++b)
    {
        for (int n = 0; n < blockSize; ++n)
        {
            const float v = testSignal (playHead.ppq + ppqPerSample * n);
            buffer.setSample (0, n, v);
            buffer.setSample (1, n, v);
        }

        juce::AudioBuffer<float> dry (2, blockSize);
        dry.makeCopyOf (buffer);

        proc.processBlock (buffer, midi);

        const double blockStart = playHead.ppq;
        const bool   inRegion   = blockStart >= 8.0 && blockStart < 16.0;

        for (int n = 0; n < blockSize; ++n)
        {
            const float out = buffer.getSample (0, n);
            if (! std::isfinite (out)) s.finite = false;

            s.peak    = juce::jmax (s.peak,    (double) std::abs (out));
            s.dryPeak = juce::jmax (s.dryPeak, (double) std::abs (dry.getSample (0, n)));
            sumSq += (double) out * out;
            ++counted;

            if (inRegion)
                s.maxDelta = juce::jmax (s.maxDelta,
                                         (double) std::abs (out - dry.getSample (0, n)));
        }

        playHead.ppq += ppqPerSample * blockSize;
    }

    s.rms = counted > 0 ? std::sqrt (sumSq / counted) : 0.0;

    // An effect may lift the level, but more than 6 dB means the gain
    // staging is wrong, not that the effect is loud by design.
    const bool changed = s.maxDelta > 1.0e-4;
    const bool quiet   = s.finite && s.peak < 1.0;
    const bool sane    = s.finite && s.gainDb() <= 6.0;

    const char* verdict = ! s.finite ? "NOT FINITE"
                        : ! changed  ? "NO EFFECT"
                        : ! quiet    ? "CLIPS"
                        : ! sane     ? "HOT"
                        :              "ok";
    std::printf ("  %-9s  peak %6.3f  rms %6.3f  change %6.3f  gain %+5.1f dB   %s\n",
                 label, s.peak, s.rms, s.maxDelta, s.gainDb(), verdict);

    proc.setPlayHead (nullptr);
    return s;
}

} // namespace

int main()
{
    juce::ScopedJuceInitialiser_GUI juceInit;

    std::printf ("Pastel offline render — %d effects, %.0f Hz\n\n",
                 EffectFactory::getNumEffects(), sampleRate);

    int failures = 0;
    for (int i = 0; i < EffectFactory::getNumEffects(); ++i)
    {
        const auto& info = EffectFactory::getInfo (i);
        const auto s = runEffect (i, info.name);
        if (! s.finite || s.peak >= 1.0 || s.gainDb() > 6.0 || s.maxDelta <= 1.0e-4)
            ++failures;
    }

    // A take with nothing painted on it must come out exactly as it went in.
    {
        PastelProcessor proc;
        proc.setPlayConfigDetails (2, 2, sampleRate, blockSize);
        proc.prepareToPlay (sampleRate, blockSize);
        FakePlayHead playHead;
        proc.setPlayHead (&playHead);

        juce::AudioBuffer<float> buffer (2, blockSize);
        juce::MidiBuffer midi;
        for (int n = 0; n < blockSize; ++n)
            buffer.setSample (0, n, testSignal (n * 0.001)), buffer.setSample (1, n, 0.0f);

        juce::AudioBuffer<float> dry (2, blockSize);
        dry.makeCopyOf (buffer);
        proc.processBlock (buffer, midi);

        double diff = 0.0;
        for (int n = 0; n < blockSize; ++n)
            diff = juce::jmax (diff, (double) std::abs (buffer.getSample (0, n) - dry.getSample (0, n)));

        std::printf ("\n  %-9s  max change %6.3f   %s\n", "bypass", diff,
                     diff < 1.0e-9 ? "ok" : "LEAKS");
        if (diff >= 1.0e-9) ++failures;
        proc.setPlayHead (nullptr);
    }

    std::printf ("\n%s\n", failures == 0 ? "all effects passed" : "FAILURES PRESENT");
    return failures == 0 ? 0 : 1;
}
