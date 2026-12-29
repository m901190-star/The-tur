#include "DropEffect.h"

namespace pastel
{

void DropEffect::prepare (double sampleRate, int numChannels, int maxBlockSize)
{
    sr = sampleRate;
    voices.resize ((size_t) juce::jmax (1, numChannels));
    for (auto& v : voices) v.prepare (sampleRate, 0.070);     // longer grain reads cleaner low

    juce::dsp::ProcessSpec spec { sampleRate, (juce::uint32) juce::jmax (1, maxBlockSize),
                                  (juce::uint32) juce::jmax (1, numChannels) };
    lowpass.prepare (spec);
    lowpass.setType (juce::dsp::StateVariableTPTFilterType::lowpass);
    reset();
}

void DropEffect::reset()
{
    for (auto& v : voices) v.reset();
    lowpass.reset();
}

void DropEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    // Amount: -12 at the top of the knob, -5 at the bottom
    const float semis  = -(5.0f + ctx.p (0) * 7.0f);
    const float ratio  = PitchShifter::semitones (semis);
    const float tone   = 400.0f + ctx.p (1) * 5600.0f;        // Tone: how dark the low voice is
    const float weight = ctx.p (2);                           // Weight: level of the low voice
    const float keepHi = ctx.p (3);                           // Lead: how much lead stays
    const float mix    = ctx.p (5);

    lowpass.setCutoffFrequency (tone);
    const int chans = juce::jmin (buffer.getNumChannels(), (int) voices.size());

    for (int c = 0; c < chans; ++c)
    {
        float* d = buffer.getWritePointer (c);
        auto&  v = voices[(size_t) c];

        for (int n = 0; n < num; ++n)
        {
            const float dry = d[start + n];
            v.write (dry);
            const float low = lowpass.processSample (c, v.read (ratio)) * (0.4f + weight * 0.9f);
            const float wet = dry * (0.25f + keepHi * 0.75f) + low;
            d[start + n] = dry + mix * (wet - dry);
        }
    }
}

} // namespace pastel
