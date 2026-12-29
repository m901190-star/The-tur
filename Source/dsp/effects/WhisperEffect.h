#pragma once
#include "EffectBase.h"
#include <vector>

namespace pastel
{
/** Noise shaped by the voice's own envelope, laid under it as breath. */
class WhisperEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    std::vector<float> env;
    juce::Random rng;
    juce::dsp::StateVariableTPTFilter<float> band;
    juce::dsp::StateVariableTPTFilter<float> voiceCut;
    double sr = 44100.0;
};
}
