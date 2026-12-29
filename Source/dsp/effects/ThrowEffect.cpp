#include "ThrowEffect.h"

namespace pastel
{

void ThrowEffect::prepare (double sampleRate, int numChannels, int maxBlockSize)
{
    sr = sampleRate;
    const int len = (int) (sampleRate * 4.0) + 8;          // up to four seconds
    line.assign ((size_t) juce::jmax (1, numChannels), std::vector<float> ((size_t) len, 0.0f));

    juce::dsp::ProcessSpec spec { sampleRate, (juce::uint32) juce::jmax (1, maxBlockSize),
                                  (juce::uint32) juce::jmax (1, numChannels) };
    damp.prepare (spec);
    damp.setType (juce::dsp::StateVariableTPTFilterType::lowpass);
    reset();
}

void ThrowEffect::reset()
{
    for (auto& ch : line) std::fill (ch.begin(), ch.end(), 0.0f);
    writePos = 0;
    damp.reset();
}

float ThrowEffect::readTap (int ch, double delaySamples) const noexcept
{
    const auto& l = line[(size_t) ch];
    const int n = (int) l.size();
    if (n == 0) return 0.0f;

    double pos = (double) writePos - delaySamples;
    while (pos < 0.0) pos += n;
    int i0 = (int) pos;
    const float frac = (float) (pos - i0);
    i0 %= n;
    return l[(size_t) i0] + frac * (l[(size_t) (i0 + 1) % n] - l[(size_t) i0]);
}

void ThrowEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    const double div      = divisionInPpq (ctx.p (0));            // Time
    const float  feedback = ctx.p (1) * 0.88f;                    // Feedback
    const float  duck     = ctx.p (2);                            // Duck: how far the dry drops
    const float  tone     = 900.0f + ctx.p (3) * 11000.0f;        // Tone
    const float  width    = ctx.p (4);                            // Width
    const float  mix      = ctx.p (5);

    const double delaySamples = juce::jlimit (16.0, sr * 3.9,
                                              div * (60.0 / ctx.bpm) * sr);
    damp.setCutoffFrequency (tone);

    const int chans = juce::jmin (buffer.getNumChannels(), (int) line.size());
    const int lineLen = line.empty() ? 0 : (int) line[0].size();
    if (lineLen == 0) return;

    for (int n = 0; n < num; ++n)
    {
        float wet[2] = { 0.0f, 0.0f };

        for (int c = 0; c < chans; ++c)
        {
            // the two sides read slightly apart as width opens
            const double d = delaySamples * (1.0 + (c == 1 ? 0.012 : -0.012) * width);
            const float  t = damp.processSample (c, readTap (c, d));

            line[(size_t) c][(size_t) writePos] =
                buffer.getSample (c, start + n) + t * feedback;

            wet[juce::jmin (c, 1)] = t;
        }

        for (int c = 0; c < chans; ++c)
        {
            float* dst = buffer.getWritePointer (c);
            const float dry = dst[start + n];
            const float t   = wet[juce::jmin (c, 1)];
            // the dry steps aside so the throw is heard
            const float ducked = dry * (1.0f - duck * juce::jmin (1.0f, std::abs (t) * 3.0f));
            dst[start + n] = dry + mix * ((ducked + t) - dry);
        }

        if (++writePos >= lineLen) writePos = 0;
    }
}

} // namespace pastel
