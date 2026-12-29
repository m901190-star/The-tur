#pragma once
#include "EffectBase.h"

namespace pastel
{
/** The tape slows to a halt: playback rate falls to zero across the region
    while the level drops with it. */
class TapeStopEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    double sr = 44100.0;
    double readPpq = 0.0;
    bool   running = false;
    juce::dsp::StateVariableTPTFilter<float> lowpass;
};
}
