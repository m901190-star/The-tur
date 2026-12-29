#include "ChoirEffect.h"

namespace pastel
{

// The voices sit a little apart in pitch and a long way apart in the image.
static constexpr float baseDetune[ChoirEffect::numVoices] = { -0.17f, 0.13f, -0.31f, 0.26f };
static constexpr float basePan   [ChoirEffect::numVoices] = { -0.85f, 0.80f, -0.45f, 0.50f };
static constexpr float lfoRate   [ChoirEffect::numVoices] = {  0.31f, 0.43f,  0.23f, 0.37f };

void ChoirEffect::prepare (double sampleRate, int numChannels, int maxBlockSize)
{
    sr = sampleRate;
    chans.resize ((size_t) juce::jmax (1, numChannels));
    for (auto& c : chans)
        for (int v = 0; v < numVoices; ++v)
        {
            c.v[(size_t) v].prepare (sampleRate, 0.050 + 0.008 * v);
            c.v[(size_t) v].setPhase (v * 0.25);
        }

    juce::dsp::ProcessSpec spec { sampleRate, (juce::uint32) juce::jmax (1, maxBlockSize),
                                  (juce::uint32) juce::jmax (1, numChannels) };
    shelf.prepare (spec);
    shelf.setType (juce::dsp::StateVariableTPTFilterType::highpass);
    reset();
}

void ChoirEffect::reset()
{
    for (auto& c : chans) for (auto& v : c.v) v.reset();
    lfoPhase.fill (0.0f);
    shelf.reset();
}

void ChoirEffect::process (const EffectContext& ctx, juce::AudioBuffer<float>& buffer, int start, int num)
{
    const float size    = ctx.p (0);                       // Size: how many voices are audible
    const float detune  = 0.2f + ctx.p (1) * 2.4f;         // Detune
    const float drift   = ctx.p (2);                       // Drift: slow wander
    const float spread  = ctx.p (3);                       // Spread
    const float lowCut  = 90.0f + ctx.p (4) * 500.0f;      // Low cut
    const float mix     = ctx.p (5);

    shelf.setCutoffFrequency (lowCut);
    const int chansN = juce::jmin (buffer.getNumChannels(), (int) chans.size());
    const float lfoInc[numVoices] = { lfoRate[0] / (float) sr, lfoRate[1] / (float) sr,
                                      lfoRate[2] / (float) sr, lfoRate[3] / (float) sr };

    // how many of the four are let through
    const float voiceGain[numVoices] = { 1.0f,
                                         juce::jlimit (0.0f, 1.0f, size * 3.0f),
                                         juce::jlimit (0.0f, 1.0f, (size - 0.33f) * 3.0f),
                                         juce::jlimit (0.0f, 1.0f, (size - 0.66f) * 3.0f) };

    for (int n = 0; n < num; ++n)
    {
        float out[2] = { 0.0f, 0.0f };

        for (int c = 0; c < chansN; ++c)
        {
            const float dry = buffer.getSample (c, start + n);

            for (int v = 0; v < numVoices; ++v)
            {
                auto& ps = chans[(size_t) c].v[(size_t) v];
                ps.write (dry);
                if (voiceGain[v] <= 0.0f) { ps.read (1.0f); continue; }

                const float wander = std::sin (lfoPhase[(size_t) v] * juce::MathConstants<float>::twoPi)
                                   * drift * 0.22f;
                const float semis  = baseDetune[v] * detune + wander;
                const float s = ps.read (PitchShifter::semitones (semis)) * voiceGain[v] * 0.44f;

                const float pan = basePan[v] * spread;
                out[0] += s * (0.5f - pan * 0.5f);
                out[1] += s * (0.5f + pan * 0.5f);
            }
        }

        for (int v = 0; v < numVoices; ++v)
        {
            lfoPhase[(size_t) v] += lfoInc[v];
            if (lfoPhase[(size_t) v] >= 1.0f) lfoPhase[(size_t) v] -= 1.0f;
        }

        const float norm = 1.0f / (float) juce::jmax (1, chansN);
        for (int c = 0; c < chansN; ++c)
        {
            float* d = buffer.getWritePointer (c);
            const float dry = d[start + n];
            const float ens = shelf.processSample (c, out[juce::jmin (c, 1)] * norm);
            d[start + n] = dry + mix * ((dry * 0.72f + ens) - dry);
        }
    }
}

} // namespace pastel
