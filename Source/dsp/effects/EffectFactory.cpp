#include "EffectFactory.h"
#include "ChopEffect.h"
#include "StutterEffect.h"
#include "ReverseEffect.h"
#include "TapeStopEffect.h"
#include "HarmonyEffect.h"
#include "WashEffect.h"

namespace pastel
{

static const EffectInfo infos[] =
{
    { "Chop", "rhythmic gate", 0xE0719A,
      { "Rate", "Depth", "Gate", "Swing", "Smooth", "Mix" },
      { 0.72f, 0.86f, 0.42f, 0.5f, 0.12f, 1.0f } },

    { "Stutter", "retrigger", 0x3FA78C,
      { "Slice", "Accel", "Decay", "Sag", "Fade", "Mix" },
      { 0.72f, 0.0f, 0.25f, 0.0f, 0.25f, 1.0f } },

    { "Reverse", "play backwards", 0x4C72C4,
      { "Speed", "Pieces", "Edges", "—", "—", "Mix" },
      { 0.33f, 0.0f, 0.2f, 0.5f, 0.5f, 1.0f } },

    { "TapeStop", "pitch halt", 0xE2924A,
      { "Curve", "Rest", "Damp", "Fade", "—", "Mix" },
      { 0.45f, 0.0f, 0.6f, 0.7f, 0.5f, 1.0f } },

    { "Harmony", "scale voices", 0xA95FC4,
      { "Key", "Scale", "Voice 1", "Voice 2", "Spread", "Mix" },
      { 0.0f, 0.0f, 0.33f, 0.5f, 0.6f, 0.55f } },

    { "Wash", "reverb bloom", 0x7FB4E0,
      { "Size", "Bloom", "Damp", "Width", "Low cut", "Mix" },
      { 0.7f, 0.8f, 0.4f, 0.8f, 0.25f, 0.6f } },
};

static_assert ((int) (sizeof (infos) / sizeof (infos[0])) == numImplementedEffects,
               "EffectId and the info table must stay in step");

int EffectFactory::getNumEffects() { return numImplementedEffects; }

const EffectInfo& EffectFactory::getInfo (int effectId)
{
    return infos[(size_t) juce::jlimit (0, numImplementedEffects - 1, effectId)];
}

juce::Colour EffectFactory::getColour (int effectId)
{
    return juce::Colour (getInfo (effectId).colour).withAlpha (1.0f);
}

std::unique_ptr<EffectBase> EffectFactory::create (int effectId)
{
    switch (effectId)
    {
        case fxChop:     return std::make_unique<ChopEffect>();
        case fxStutter:  return std::make_unique<StutterEffect>();
        case fxReverse:  return std::make_unique<ReverseEffect>();
        case fxTapeStop: return std::make_unique<TapeStopEffect>();
        case fxHarmony:  return std::make_unique<HarmonyEffect>();
        case fxWash:     return std::make_unique<WashEffect>();
        default:         return std::make_unique<ChopEffect>();
    }
}

} // namespace pastel
