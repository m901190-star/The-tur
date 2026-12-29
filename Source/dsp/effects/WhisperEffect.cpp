#include "WhisperEffect.h"

namespace pastel
{

void WhisperEffect::prepare (double sampleRate, int numChannels, int maxBlockSize)
{
    sr = sampleRate;
    env.assign ((size_t) juce::jmax (1, numChannels), 0.0f);

    juce::dsp::ProcessSpec spec { sampleRate, (juce::uint32) juce::jmax (1, maxBlockSize),
                                  (juce::uint32) juce::jmax (1, numChannels) };
    band.prepare (spec);
    band.setType (juce::dsp::StateVariableTPTFilterType::bandpass);
    voiceCut.prepare (spec);
    voiceCut.setType (juce::dsp::StateVariableTPTFilterType::highpass);
    reset();
}

void WhisperEffect::reset()
{
    std::fill (env.begin(), env.end(), 0.0f);
    band.reset();
    voiceCut.reset();
}

void WhisperEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    const float centre = 900.0f + ctx.p (0) * 5200.0f;      // Air: where the breath sits
    const float width  = 0.4f + ctx.p (1) * 2.6f;           // Width of the band
    const float follow = 0.0008f + (1.0f - ctx.p (2)) * 0.02f;  // Follow: envelope speed
    const float amount = ctx.p (3);                         // Breath level
    const float thin   = ctx.p (4);                         // Thin: how much voice is left
    const float mix    = ctx.p (5);

    band.setCutoffFrequency (centre);
    band.setResonance (width);
    voiceCut.setCutoffFrequency (160.0f + thin * 1800.0f);

    const int chansN = juce::jmin (buffer.getNumChannels(), (int) env.size());

    for (int c = 0; c < chansN; ++c)
    {
        float* d = buffer.getWritePointer (c);
        float& e = env[(size_t) c];

        for (int n = 0; n < num; ++n)
        {
            const float dry = d[start + n];
            const float rect = std::abs (dry);
            e += (rect > e ? 0.25f : follow) * (rect - e);

            const float noise = rng.nextFloat() * 2.0f - 1.0f;
            // the bandpass already adds resonant gain, so the breath is scaled
            // against it rather than piled on top
            const float resComp = 1.0f / (0.6f + width * 0.8f);
            const float breath = band.processSample (c, noise) * e * amount * 2.6f * resComp;
            const float voiced = voiceCut.processSample (c, dry) * (1.0f - thin * 0.6f);

            d[start + n] = dry + mix * ((voiced + breath) - dry);
        }
    }
}

} // namespace pastel
