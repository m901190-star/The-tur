#pragma once
#include "EffectBase.h"

namespace pastel
{
/** Retrigger: grabs one slice and repeats it, optionally shrinking the
    slice as the region goes on so it accelerates into a roll. */
class StutterEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    double sr = 44100.0;
};
}
