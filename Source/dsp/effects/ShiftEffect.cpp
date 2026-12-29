#include "ShiftEffect.h"

namespace pastel
{

void ShiftEffect::prepare (double sampleRate, int numChannels, int)
{
    sr = sampleRate;
    voices.resize ((size_t) juce::jmax (1, numChannels));
    for (auto& v : voices) v.prepare (sampleRate, 0.050);
    reset();
}

void ShiftEffect::reset() { for (auto& v : voices) v.reset(); }

void ShiftEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    const float from  = (ctx.p (0) - 0.5f) * 24.0f;        // From, semitones
    const float to    = (ctx.p (1) - 0.5f) * 24.0f;        // To, semitones
    const float curve = 0.25f + ctx.p (2) * 3.5f;          // Curve
    const float hold  = ctx.p (3) * 0.8f;                  // Hold: how long it waits before moving
    const float mix   = ctx.p (5);

    const int chans = juce::jmin (buffer.getNumChannels(), (int) voices.size());

    for (int c = 0; c < chans; ++c)
    {
        float* d = buffer.getWritePointer (c);
        auto&  v = voices[(size_t) c];

        for (int n = 0; n < num; ++n)
        {
            double prog = ctx.progressAt (n);
            prog = hold < 1.0 ? juce::jlimit (0.0, 1.0, (prog - hold) / (1.0 - hold)) : 0.0;

            const float semis = from + (to - from) * std::pow ((float) prog, curve);
            const float dry = d[start + n];
            v.write (dry);
            const float wet = v.read (PitchShifter::semitones (semis));
            d[start + n] = dry + mix * (wet - dry);
        }
    }
}

} // namespace pastel
