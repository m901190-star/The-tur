#include "RobotEffect.h"

namespace pastel
{

void RobotEffect::prepare (double sampleRate, int numChannels, int maxBlockSize)
{
    sr = sampleRate;
    chans.resize ((size_t) juce::jmax (1, numChannels));
    for (auto& c : chans)
        c.comb.assign ((size_t) (sampleRate * 0.03) + 8, 0.0f);

    juce::dsp::ProcessSpec spec { sampleRate, (juce::uint32) juce::jmax (1, maxBlockSize),
                                  (juce::uint32) juce::jmax (1, numChannels) };
    tilt.prepare (spec);
    tilt.setType (juce::dsp::StateVariableTPTFilterType::bandpass);
    reset();
}

void RobotEffect::reset()
{
    for (auto& c : chans) { std::fill (c.comb.begin(), c.comb.end(), 0.0f); c.combPos = 0; c.env = 0.0f; }
    phase = 0.0;
    tilt.reset();
}

void RobotEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    // Note: the carrier, two octaves of chromatic steps from 55 Hz
    const int   note    = (int) (ctx.p (0) * 24.0f + 0.5f);
    const float carrier = 55.0f * std::pow (2.0f, note / 12.0f);
    const float combAmt = ctx.p (1);                       // Metal
    const float formant = 300.0f + ctx.p (2) * 2400.0f;    // Formant
    const float gate    = ctx.p (3);                       // Gate: how hard it clamps on silence
    const float mix     = ctx.p (5);

    tilt.setCutoffFrequency (formant);
    tilt.setResonance (0.6f + combAmt * 2.4f);

    const double inc = carrier / sr;
    const int chansN = juce::jmin (buffer.getNumChannels(), (int) chans.size());

    // the comb is tuned to the carrier, which is what makes it sound built
    const double combDelay = juce::jlimit (2.0, (double) chans[0].comb.size() - 2.0, sr / carrier);

    for (int n = 0; n < num; ++n)
    {
        const float osc = std::sin ((float) phase * juce::MathConstants<float>::twoPi);

        for (int c = 0; c < chansN; ++c)
        {
            auto& ch = chans[(size_t) c];
            float* d = buffer.getWritePointer (c);
            const float dry = d[start + n];

            // follow the envelope so the robot only speaks when the voice does
            const float rect = std::abs (dry);
            ch.env += (rect > ch.env ? 0.01f : 0.0005f) * (rect - ch.env);

            float v = dry * osc;

            const int len = (int) ch.comb.size();
            const int rp  = (ch.combPos - (int) combDelay + len) % len;
            const float delayed = ch.comb[(size_t) rp];
            v += delayed * combAmt * 0.72f;
            ch.comb[(size_t) ch.combPos] = v;
            if (++ch.combPos >= len) ch.combPos = 0;

            v = tilt.processSample (c, v) * 1.15f;
            v = std::tanh (v * 1.4f);
            v *= 1.0f - gate * (1.0f - juce::jmin (1.0f, ch.env * 12.0f));

            d[start + n] = dry + mix * (v - dry);
        }

        phase += inc;
        if (phase >= 1.0) phase -= 1.0;
    }
}

} // namespace pastel
