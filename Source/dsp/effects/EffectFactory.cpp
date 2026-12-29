#include "EffectFactory.h"
#include "ChopEffect.h"
#include "StutterEffect.h"
#include "ReverseEffect.h"
#include "TapeStopEffect.h"
#include "HarmonyEffect.h"
#include "WashEffect.h"
#include "ThrowEffect.h"
#include "DropEffect.h"
#include "ChoirEffect.h"
#include "RobotEffect.h"
#include "WhisperEffect.h"
#include "ShiftEffect.h"
#include "HighEffect.h"
#include "MuteEffect.h"

namespace pastel
{

static const EffectInfo infos[] =
{
    { "Chop", "Rhythmic gate", 0xFF6FA5,
      { "Rate", "Depth", "Gate", "Swing", "Smooth", "Mix" },
      { 0.72f, 0.86f, 0.42f, 0.5f, 0.12f, 1.0f } },

    { "Stutter", "Retrigger", 0x2ED3A7,
      { "Slice", "Accel", "Decay", "Sag", "Fade", "Mix" },
      { 0.72f, 0.0f, 0.25f, 0.0f, 0.25f, 1.0f } },

    { "Reverse", "Play backwards", 0x5B8DEF,
      { "Speed", "Pieces", "Edges", "—", "—", "Mix" },
      { 0.33f, 0.0f, 0.2f, 0.5f, 0.5f, 1.0f } },

    { "TapeStop", "Pitch halt", 0xFF9F43,
      { "Curve", "Rest", "Damp", "Fade", "—", "Mix" },
      { 0.45f, 0.0f, 0.6f, 0.7f, 0.5f, 1.0f } },

    { "Harmony", "Scale voices", 0xC77DFF,
      { "Key", "Scale", "Voice 1", "Voice 2", "Spread", "Mix" },
      { 0.0f, 0.0f, 0.33f, 0.5f, 0.6f, 0.55f } },

    { "Wash", "Reverb bloom", 0x64D2FF,
      { "Size", "Bloom", "Damp", "Width", "Low cut", "Mix" },
      { 0.7f, 0.8f, 0.4f, 0.8f, 0.25f, 0.6f } },

    { "Throw", "Delay toss", 0xFF5E5B,
      { "Time", "Feedback", "Duck", "Tone", "Width", "Mix" },
      { 0.72f, 0.45f, 0.5f, 0.55f, 0.7f, 0.5f } },

    { "Drop", "Octave down", 0x8E7CFF,
      { "Amount", "Tone", "Weight", "Lead", "—", "Mix" },
      { 1.0f, 0.35f, 0.6f, 0.7f, 0.5f, 0.7f } },

    { "Choir", "Ensemble", 0xFFD166,
      { "Size", "Detune", "Drift", "Spread", "Low cut", "Mix" },
      { 0.75f, 0.45f, 0.5f, 0.85f, 0.3f, 0.5f } },

    { "Robot", "Formant freeze", 0x9AA7B4,
      { "Note", "Metal", "Formant", "Gate", "—", "Mix" },
      { 0.0f, 0.4f, 0.45f, 0.6f, 0.5f, 0.85f } },

    { "Whisper", "Breath layer", 0xD8CFC2,
      { "Air", "Width", "Follow", "Breath", "Thin", "Mix" },
      { 0.45f, 0.4f, 0.6f, 0.55f, 0.35f, 0.7f } },

    { "Shift", "Pitch bend", 0x4FC3F7,
      { "From", "To", "Curve", "Hold", "—", "Mix" },
      { 0.4f, 0.5f, 0.3f, 0.1f, 0.5f, 1.0f } },

    { "High", "Telephone", 0x7BD88F,
      { "Low cut", "High cut", "Honk", "Drive", "—", "Mix" },
      { 0.35f, 0.3f, 0.45f, 0.3f, 0.5f, 1.0f } },

    { "Mute", "Silence", 0x7C8794,
      { "In", "Out", "Floor", "—", "—", "Mix" },
      { 0.05f, 0.05f, 0.0f, 0.5f, 0.5f, 1.0f } },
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
        case fxThrow:    return std::make_unique<ThrowEffect>();
        case fxDrop:     return std::make_unique<DropEffect>();
        case fxChoir:    return std::make_unique<ChoirEffect>();
        case fxRobot:    return std::make_unique<RobotEffect>();
        case fxWhisper:  return std::make_unique<WhisperEffect>();
        case fxShift:    return std::make_unique<ShiftEffect>();
        case fxHigh:     return std::make_unique<HighEffect>();
        case fxMute:     return std::make_unique<MuteEffect>();
        default:         return std::make_unique<ChopEffect>();
    }
}

} // namespace pastel
