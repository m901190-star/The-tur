#include "WashEffect.h"

namespace pastel
{

void WashEffect::prepare (double sampleRate, int numChannels, int maxBlockSize)
{
    sr = sampleRate;
    juce::dsp::ProcessSpec spec { sampleRate, (juce::uint32) juce::jmax (1, maxBlockSize),
                                  (juce::uint32) juce::jmax (1, numChannels) };
    reverb.prepare (spec);
    highpass.prepare (spec);
    highpass.setType (juce::dsp::StateVariableTPTFilterType::highpass);
    reset();
}

void WashEffect::reset()
{
    reverb.reset();
    highpass.reset();
}

void WashEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    const float size   = 0.25f + ctx.p (0) * 0.75f;      // Size
    const float bloom  = ctx.p (1);                      // Bloom: how much it opens up
    const float damp   = ctx.p (2);                      // Damp
    const float width  = ctx.p (3);                      // Width
    const float lowCut = 60.0f + ctx.p (4) * 740.0f;     // Low cut
    const float mix    = ctx.p (5);

    const double prog = ctx.progressAt (num / 2);
    const float  grow = (float) (bloom * prog + (1.0 - bloom) * 0.55);

    juce::dsp::Reverb::Parameters rp;
    rp.roomSize   = juce::jlimit (0.0f, 1.0f, size);
    rp.damping    = juce::jlimit (0.0f, 1.0f, damp);
    rp.width      = juce::jlimit (0.0f, 1.0f, width);
    rp.wetLevel   = juce::jlimit (0.0f, 1.0f, grow);
    rp.dryLevel   = 0.0f;                                 // the wet path is reverb only
    rp.freezeMode = 0.0f;
    reverb.setParameters (rp);

    highpass.setCutoffFrequency (lowCut);

    const int chans = buffer.getNumChannels();

    // Run the reverb on a copy so we can blend it against the dry signal.
    juce::AudioBuffer<float> wet (chans, num);
    for (int c = 0; c < chans; ++c)
        wet.copyFrom (c, 0, buffer, c, start, num);

    juce::dsp::AudioBlock<float> block (wet);
    reverb.process (juce::dsp::ProcessContextReplacing<float> (block));

    for (int c = 0; c < chans; ++c)
    {
        float* w = wet.getWritePointer (c);
        float* d = buffer.getWritePointer (c);
        for (int n = 0; n < num; ++n)
        {
            const float filtered = highpass.processSample (c, w[n]);
            const float dry = d[start + n];
            d[start + n] = dry + mix * ((dry + filtered) - dry);
        }
    }
}

} // namespace pastel
