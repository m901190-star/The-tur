#pragma once
#include "EffectBase.h"
#include <array>

namespace pastel
{
/** Two extra voices above the lead, snapped to a scale.

    A delay-line pitch shifter: two taps run through the line at a rate set
    by the interval and crossfade so the seam stays out of the way. Cheap,
    and on short painted phrases it sits well under the dry voice. */
class HarmonyEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    struct Voice
    {
        double phase = 0.0;              // 0..1 across the window
        float  read (const juce::AudioBuffer<float>& line, int ch, int writePos, double delaySamples) const;
    };

    static float semitoneRatio (int semis) noexcept { return std::pow (2.0f, semis / 12.0f); }

    juce::AudioBuffer<float> line;
    int    writePos = 0;
    double sr       = 44100.0;
    std::array<Voice, 2> voices;
    double windowSamples = 2048.0;
};
}
