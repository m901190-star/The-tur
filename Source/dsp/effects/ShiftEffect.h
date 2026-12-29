#pragma once
#include "EffectBase.h"
#include "PitchShifter.h"
#include <vector>

namespace pastel
{
/** A pitch bend across the region: starts off-pitch and arrives, or leaves. */
class ShiftEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    std::vector<PitchShifter> voices;
    double sr = 44100.0;
};
}
