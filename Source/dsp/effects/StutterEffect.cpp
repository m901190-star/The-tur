#include "StutterEffect.h"

namespace pastel
{

void StutterEffect::prepare (double sampleRate, int, int) { sr = sampleRate; }
void StutterEffect::reset() {}

void StutterEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    if (ctx.capture == nullptr) return;

    const double baseDiv = divisionInPpq (ctx.p (0));            // Slice
    const float  accel   = ctx.p (1);                            // Accelerate
    const float  feel    = ctx.p (2);                            // Decay per repeat
    const float  jitter  = ctx.p (3);                            // Pitch drop per repeat
    const float  xfade   = 0.001f + ctx.p (4) * 0.019f;          // Crossfade, s
    const float  mix     = ctx.p (5);

    const int    chans   = buffer.getNumChannels();
    const double xfadePpq = ctx.capture->samplesToPpq (xfade * sr);

    for (int n = 0; n < num; ++n)
    {
        const double prog     = ctx.progressAt (n);
        const double div      = baseDiv * (1.0 - 0.75 * accel * prog);   // slices shorten
        const double sincePpq = ctx.ppqAt (n) - ctx.regionStartPpq;

        const double sliceIdx = div > 1.0e-6 ? std::floor (sincePpq / div) : 0.0;
        double       inSlice  = sincePpq - sliceIdx * div;

        // each repeat reads a touch slower, so the pitch sags
        inSlice *= 1.0 - (double) jitter * 0.12 * juce::jmin (8.0, sliceIdx);

        const double readPpq = ctx.regionStartPpq + inSlice;
        const float  decay   = std::pow (1.0f - feel * 0.35f, (float) juce::jmin (12.0, sliceIdx));

        // equal-power crossfade over the seam
        float w = 1.0f;
        if (xfadePpq > 0.0 && inSlice < xfadePpq)
            w = (float) (inSlice / xfadePpq);

        for (int c = 0; c < chans; ++c)
        {
            float* d = buffer.getWritePointer (c);
            const float dry = d[start + n];
            const float a   = ctx.capture->read (c, readPpq);
            const float b   = ctx.capture->read (c, readPpq + div);
            const float wet = (a * w + b * (1.0f - w)) * decay;
            d[start + n] = dry + mix * (wet - dry);
        }
    }
}

} // namespace pastel
