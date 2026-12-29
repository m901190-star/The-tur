#include "HighEffect.h"

namespace pastel
{

void HighEffect::prepare (double sampleRate, int numChannels, int maxBlockSize)
{
    sr = sampleRate;
    juce::dsp::ProcessSpec spec { sampleRate, (juce::uint32) juce::jmax (1, maxBlockSize),
                                  (juce::uint32) juce::jmax (1, numChannels) };
    for (auto* f : { &hp, &lp, &peak }) f->prepare (spec);
    hp.setType   (juce::dsp::StateVariableTPTFilterType::highpass);
    lp.setType   (juce::dsp::StateVariableTPTFilterType::lowpass);
    peak.setType (juce::dsp::StateVariableTPTFilterType::bandpass);
    reset();
}

void HighEffect::reset() { hp.reset(); lp.reset(); peak.reset(); }

void HighEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    const float low   = 180.0f + ctx.p (0) * 1100.0f;        // Low cut
    const float high  = 1600.0f + ctx.p (1) * 5400.0f;       // High cut
    const float honk  = ctx.p (2);                           // Honk: the midrange peak
    const float drive = 1.0f + ctx.p (3) * 7.0f;             // Drive
    const float mix   = ctx.p (5);

    hp.setCutoffFrequency (low);
    lp.setCutoffFrequency (juce::jmax (high, low * 1.4f));
    peak.setCutoffFrequency (juce::jlimit (400.0f, 3000.0f, (low + high) * 0.35f));
    peak.setResonance (0.7f + honk * 3.0f);

    const int chansN = buffer.getNumChannels();

    for (int c = 0; c < chansN; ++c)
    {
        float* d = buffer.getWritePointer (c);
        for (int n = 0; n < num; ++n)
        {
            const float dry = d[start + n];
            float v = lp.processSample (c, hp.processSample (c, dry));
            v += peak.processSample (c, v) * honk * 1.3f;
            v /= 1.0f + honk * 0.9f;                       // keep the peak from adding level
            v = std::tanh (v * drive) / std::tanh (drive) * 0.78f;
            d[start + n] = dry + mix * (v - dry);
        }
    }
}

} // namespace pastel
