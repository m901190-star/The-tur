#include "MuteEffect.h"

namespace pastel
{

void MuteEffect::prepare (double sampleRate, int, int) { sr = sampleRate; reset(); }
void MuteEffect::reset() { env = 1.0f; }

void MuteEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    const float fadeIn  = 0.5f + ctx.p (0) * 120.0f;     // In, ms
    const float fadeOut = 0.5f + ctx.p (1) * 120.0f;     // Out, ms
    const float floorDb = -60.0f + ctx.p (2) * 54.0f;    // Floor: not always all the way down
    const float mix     = ctx.p (5);

    const float target = juce::Decibels::decibelsToGain (floorDb, -60.0f);
    const int   chansN = buffer.getNumChannels();

    const double regionLen = ctx.regionEndPpq - ctx.regionStartPpq;
    const double ppqPerMs  = ctx.ppqPerSample * sr / 1000.0;
    const double inPpq     = juce::jmin (regionLen * 0.49, (double) fadeIn  * ppqPerMs);
    const double outPpq    = juce::jmin (regionLen * 0.49, (double) fadeOut * ppqPerMs);

    for (int n = 0; n < num; ++n)
    {
        const double since = ctx.ppqAt (n) - ctx.regionStartPpq;
        const double until = ctx.regionEndPpq - ctx.ppqAt (n);

        float g = target;
        if (inPpq  > 0.0 && since < inPpq)  g = 1.0f + (target - 1.0f) * (float) (since / inPpq);
        if (outPpq > 0.0 && until < outPpq) g = juce::jmax (g, 1.0f + (target - 1.0f) * (float) (until / outPpq));
        env = g;

        for (int c = 0; c < chansN; ++c)
        {
            float* d = buffer.getWritePointer (c);
            const float dry = d[start + n];
            d[start + n] = dry + mix * (dry * env - dry);
        }
    }
}

} // namespace pastel
