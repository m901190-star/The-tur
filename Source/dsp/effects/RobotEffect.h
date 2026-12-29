#pragma once
#include "EffectBase.h"
#include <array>
#include <vector>

namespace pastel
{
/** Ring modulation against a fixed carrier, with a comb to stiffen it:
    the pitch of the voice is replaced by the pitch of the machine. */
class RobotEffect : public EffectBase
{
public:
    void prepare (double sampleRate, int numChannels, int maxBlockSize) override;
    void reset() override;
    void process (const EffectContext&, juce::AudioBuffer<float>&, int start, int num) override;

private:
    struct Chan
    {
        std::vector<float> comb;
        int   combPos = 0;
        float env = 0.0f;
    };
    std::vector<Chan> chans;
    double phase = 0.0;
    double sr = 44100.0;
    juce::dsp::StateVariableTPTFilter<float> tilt;
};
}
