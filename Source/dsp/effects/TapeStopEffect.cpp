#include "TapeStopEffect.h"

namespace pastel
{

void TapeStopEffect::prepare (double sampleRate, int numChannels, int maxBlockSize)
{
    sr = sampleRate;
    juce::dsp::ProcessSpec spec { sampleRate, (juce::uint32) juce::jmax (1, maxBlockSize),
                                  (juce::uint32) juce::jmax (1, numChannels) };
    lowpass.prepare (spec);
    lowpass.setType (juce::dsp::StateVariableTPTFilterType::lowpass);
    reset();
}

void TapeStopEffect::reset()
{
    readPpq = 0.0;
    running = false;
    lowpass.reset();
}

void TapeStopEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    if (ctx.capture == nullptr) return;

    const float curve   = 0.3f + ctx.p (0) * 3.2f;      // Curve: how late the drop happens
    const float floorSp = ctx.p (1) * 0.25f;            // Rest: speed it settles at
    const float damp    = ctx.p (2);                    // Damp: treble loss as it slows
    const float duck    = ctx.p (3);                    // Fade: level loss as it slows
    const float mix     = ctx.p (5);
    const int   chans   = buffer.getNumChannels();

    // Re-arm when the playhead enters the region from outside.
    if (! running || ctx.ppqAtStart < ctx.regionStartPpq || ctx.ppqAtStart > ctx.regionEndPpq + 0.5)
    {
        readPpq = juce::jmax (ctx.regionStartPpq, ctx.ppqAtStart);
        running = true;
    }

    for (int n = 0; n < num; ++n)
    {
        const double prog  = ctx.progressAt (n);
        const double speed = juce::jmax ((double) floorSp, std::pow (1.0 - prog, (double) curve));

        readPpq += ctx.ppqPerSample * speed;

        const float g = 1.0f - duck * (float) (1.0 - speed);
        const float cutoff = juce::jlimit (180.0f, 18000.0f,
                                           18000.0f * std::pow ((float) speed, damp * 2.2f));
        lowpass.setCutoffFrequency (cutoff);

        for (int c = 0; c < chans; ++c)
        {
            float* d = buffer.getWritePointer (c);
            const float dry = d[start + n];
            const float raw = ctx.capture->read (c, readPpq) * g;
            const float wet = lowpass.processSample (c, raw);
            d[start + n] = dry + mix * (wet - dry);
        }
    }

    if (ctx.ppqAt (num) >= ctx.regionEndPpq)
        running = false;
}

} // namespace pastel
