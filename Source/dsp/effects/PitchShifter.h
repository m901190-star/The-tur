#pragma once
#include <juce_audio_basics/juce_audio_basics.h>
#include <array>

namespace pastel
{

/** A delay-line pitch shifter.

    Two taps run through a short line at a rate set by the interval and
    crossfade with a raised cosine so the seam stays out of the way. It is
    not formant-correct — on a long held note you will hear the grain — but
    on the short painted phrases this plugin is for, it sits well.

    One instance per voice per channel; call write() once per sample with
    the input, then read() for each voice you want out. */
class PitchShifter
{
public:
    void prepare (double sampleRate, double grainSeconds = 0.045)
    {
        sr = sampleRate;
        window = juce::jmax (256.0, sampleRate * grainSeconds);
        line.assign ((size_t) (window * 4.0) + 8, 0.0f);
        writePos = 0;
        phase = 0.0;
    }

    void reset()
    {
        std::fill (line.begin(), line.end(), 0.0f);
        writePos = 0;
        phase = 0.0;
    }

    void setPhase (double p) noexcept { phase = p - std::floor (p); }

    void write (float sample) noexcept
    {
        if (line.empty()) return;
        line[(size_t) writePos] = sample;
        if (++writePos >= (int) line.size()) writePos = 0;
    }

    /** Reads the shifted signal. `ratio` is the frequency multiplier:
        2.0 is an octave up, 0.5 an octave down. Advances the grain phase,
        so call it exactly once per written sample per voice. */
    float read (float ratio) noexcept
    {
        if (line.empty()) return 0.0f;

        float out = 0.0f;
        for (int tap = 0; tap < 2; ++tap)
        {
            double ph = phase + 0.5 * tap;
            ph -= std::floor (ph);

            const double delay = juce::jlimit (1.0, window * 2.0 - 2.0, 1.0 + ph * window);
            const float  gain  = 0.5f * (1.0f - std::cos ((float) ph * juce::MathConstants<float>::twoPi));
            out += tapAt (delay) * gain;
        }

        phase += ((double) ratio - 1.0) / window;
        phase -= std::floor (phase);
        return out;
    }

    static float semitones (float s) noexcept { return std::pow (2.0f, s / 12.0f); }

private:
    float tapAt (double delaySamples) const noexcept
    {
        const int n = (int) line.size();
        double pos = (double) writePos - delaySamples;
        while (pos < 0.0) pos += n;

        int i0 = (int) pos;
        const float frac = (float) (pos - i0);
        i0 %= n;
        const int i1 = (i0 + 1) % n;
        return line[(size_t) i0] + frac * (line[(size_t) i1] - line[(size_t) i0]);
    }

    std::vector<float> line;
    int    writePos = 0;
    double phase    = 0.0;
    double window   = 2048.0;
    double sr       = 44100.0;
};

/** The scales the pitched effects snap to. */
namespace Scales
{
    inline int interval (int degrees, bool minorScale) noexcept
    {
        static const int major[] = { 0, 2, 4, 5, 7, 9, 11 };
        static const int minor[] = { 0, 2, 3, 5, 7, 8, 10 };
        const int* steps = minorScale ? minor : major;
        const int oct = degrees / 7, within = degrees % 7;
        return steps[within] + 12 * oct;
    }
}

} // namespace pastel
