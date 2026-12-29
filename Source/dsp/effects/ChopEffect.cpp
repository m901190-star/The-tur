#include "ChopEffect.h"

namespace pastel
{

void ChopEffect::prepare (double sampleRate, int, int) { sr = sampleRate; reset(); }
void ChopEffect::reset() { env = 0.0f; }

void ChopEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    const double div    = divisionInPpq (ctx.p (0));          // Rate
    const float  depth  = ctx.p (1);                          // Depth
    const float  gate   = juce::jlimit (0.05f, 0.95f, ctx.p (2)); // Gate: duty cycle
    const float  swing  = (ctx.p (3) - 0.5f) * 0.66f;         // Swing
    const float  smooth = 0.5f + ctx.p (4) * 40.0f;           // Smooth, ms
    const float  mix    = ctx.p (5);

    const float coeff = (float) std::exp (-1.0 / (sr * smooth * 0.001));
    const int   chans = buffer.getNumChannels();

    for (int n = 0; n < num; ++n)
    {
        const double sincePpq = ctx.ppqAt (n) - ctx.regionStartPpq;
        const double slice    = sincePpq / div;
        double phase          = slice - std::floor (slice);

        // push every other slice late or early
        if (((int) std::floor (slice) & 1) != 0)
            phase = juce::jlimit (0.0, 1.0, phase - swing);

        const float target = phase < gate ? 1.0f : 1.0f - depth;
        env = target + coeff * (env - target);

        for (int c = 0; c < chans; ++c)
        {
            float* d = buffer.getWritePointer (c);
            const float dry = d[start + n];
            d[start + n] = dry + mix * (dry * env - dry);
        }
    }
}

} // namespace pastel
