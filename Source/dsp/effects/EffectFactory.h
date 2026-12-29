#pragma once
#include "EffectBase.h"
#include <memory>

namespace pastel
{

/** The palette. The order is the on-screen order and the saved effect id,
    so only ever append to this list. */
enum EffectId
{
    fxChop = 0, fxStutter, fxReverse, fxTapeStop, fxHarmony, fxWash,
    fxThrow, fxDrop, fxChoir, fxRobot, fxWhisper, fxShift, fxHigh, fxMute,
    numImplementedEffects
};

namespace EffectFactory
{
    int               getNumEffects();
    const EffectInfo& getInfo (int effectId);
    juce::Colour      getColour (int effectId);
    std::unique_ptr<EffectBase> create (int effectId);
}

} // namespace pastel
