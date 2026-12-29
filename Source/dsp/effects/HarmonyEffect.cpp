#include "HarmonyEffect.h"

namespace pastel
{

// Major and minor scales as semitone offsets from the root.
static const int majorSteps[] = { 0, 2, 4, 5, 7, 9, 11 };
static const int minorSteps[] = { 0, 2, 3, 5, 7, 8, 10 };

/** The nearest scale tone `degrees` above the root, in semitones. */
static int scaleInterval (int degrees, bool minorScale) noexcept
{
    const int* steps = minorScale ? minorSteps : majorSteps;
    const int octave = degrees / 7;
    const int within = degrees % 7;
    return steps[within] + 12 * octave;
}

float HarmonyEffect::Voice::read (const juce::AudioBuffer<float>& l, int ch, int wp, double delaySamples) const
{
    const int n = l.getNumSamples();
    if (n == 0) return 0.0f;

    double pos = (double) wp - delaySamples;
    while (pos < 0.0) pos += n;

    int i0 = (int) pos;
    const float frac = (float) (pos - i0);
    i0 %= n;
    const int i1 = (i0 + 1) % n;

    const float* d = l.getReadPointer (ch);
    return d[i0] + frac * (d[i1] - d[i0]);
}

void HarmonyEffect::prepare (double sampleRate, int numChannels, int)
{
    sr = sampleRate;
    windowSamples = juce::jmax (512.0, sampleRate * 0.045);     // ~45 ms grains
    line.setSize (juce::jmax (1, numChannels), (int) (windowSamples * 4.0) + 8, false, true, true);
    reset();
}

void HarmonyEffect::reset()
{
    line.clear();
    writePos = 0;
    voices[0].phase = 0.0;
    voices[1].phase = 0.5;
}

void HarmonyEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    const int chans = juce::jmin (buffer.getNumChannels(), line.getNumChannels());
    const int lineLen = line.getNumSamples();
    if (lineLen == 0) return;

    const int  root     = (int) (ctx.p (0) * 11.0f + 0.5f);          // Key
    const bool minorKey = ctx.p (1) >= 0.5f;                         // Scale
    const int  v1Deg    = juce::jlimit (1, 7, (int) (1.0f + ctx.p (2) * 6.0f + 0.5f));  // Voice 1
    const int  v2Deg    = juce::jlimit (1, 9, (int) (1.0f + ctx.p (3) * 8.0f + 0.5f));  // Voice 2
    const float spread  = ctx.p (4);                                 // Spread
    const float mix     = ctx.p (5);
    juce::ignoreUnused (root);

    const float ratios[2] = { semitoneRatio (scaleInterval (v1Deg, minorKey)),
                              semitoneRatio (scaleInterval (v2Deg, minorKey)) };

    for (int n = 0; n < num; ++n)
    {
        for (int c = 0; c < chans; ++c)
            line.setSample (c, writePos, buffer.getSample (c, start + n));

        float wetL = 0.0f, wetR = 0.0f;

        for (int v = 0; v < 2; ++v)
        {
            auto& voice = voices[v];
            const double rate = (double) ratios[v] - 1.0;

            // two taps half a window apart, crossfaded by a raised cosine
            for (int tap = 0; tap < 2; ++tap)
            {
                double ph = voice.phase + 0.5 * tap;
                ph -= std::floor (ph);

                const double delay = juce::jlimit (1.0, windowSamples * 2.0 - 2.0,
                                                   1.0 + ph * windowSamples);
                const float  gain  = 0.5f * (1.0f - std::cos ((float) ph * juce::MathConstants<float>::twoPi));

                for (int c = 0; c < chans; ++c)
                {
                    const float s = voice.read (line, c, writePos, delay) * gain;
                    // voice 1 leans left, voice 2 leans right as spread opens
                    const float pan = (v == 0 ? -1.0f : 1.0f) * spread * 0.5f;
                    wetL += s * (0.5f - pan * 0.5f);
                    wetR += s * (0.5f + pan * 0.5f);
                }
            }

            voice.phase += rate / windowSamples;
            voice.phase -= std::floor (voice.phase);
        }

        const float norm = 0.5f / (float) juce::jmax (1, chans);
        wetL *= norm; wetR *= norm;

        for (int c = 0; c < chans; ++c)
        {
            float* d = buffer.getWritePointer (c);
            const float dry = d[start + n];
            const float wet = dry + (c == 0 ? wetL : wetR);        // harmony sits under the lead
            d[start + n] = dry + mix * (wet - dry);
        }

        if (++writePos >= lineLen) writePos = 0;
    }
}

} // namespace pastel
