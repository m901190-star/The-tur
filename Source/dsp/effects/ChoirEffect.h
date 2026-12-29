#pragma once
#include "EffectBase.h"
#include "PitchShifter.h"
#include <array>
#include <vector>

namespace pastel
{
/** Four detuned, delayed copies spread wide: one voice becomes a section. */
class ChoirEffect : public EffectBase
{
public:
    static constexpr int numVoices = 4;

    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    struct Chan { std::array<PitchShifter, numVoices> v; };
    std::vector<Chan> chans;
    std::array<float, numVoices> lfoPhase {};
    juce::dsp::StateVariableTPTFilter<float> shelf;
    double sr = 44100.0;
};
}
