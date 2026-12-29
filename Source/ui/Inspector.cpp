#include "Inspector.h"
#include "../dsp/effects/EffectFactory.h"

namespace pastel
{

Inspector::Inspector (PastelProcessor& p) : processor (p)
{
    pending = EffectFactory::getInfo (0).defaults;

    for (int i = 0; i < numRegionParams; ++i)
    {
        auto k = std::make_unique<RingKnob> ("—");
        k->formatValue = [this, i] (double v) { return formatParam (i, v); };

        k->onValueChange = [this, i]
        {
            if (loading) return;
            const float v = (float) knobs[(size_t) i]->getValue();

            if (const auto* sel = processor.getRegions().find (processor.getSelectedRegion()))
                processor.getRegions().setParam (sel->id, i, v);
            else
                pending[(size_t) i] = v;
        };

        addAndMakeVisible (*k);
        knobs[(size_t) i] = std::move (k);
    }

    refresh();
}

int Inspector::activeEffect() const
{
    if (const auto* sel = processor.getRegions().find (processor.getSelectedRegion()))
        return sel->effectId;
    return processor.getSelectedEffect();
}

juce::String Inspector::formatParam (int index, double value) const
{
    const int fx = activeEffect();
    const auto& info = EffectFactory::getInfo (fx);
    const juce::String name { info.paramNames[(size_t) index] };

    if (name == "—") return "–";

    // the parameters whose numbers mean something concrete
    if (name == "Rate" || name == "Slice" || name == "Time")
        return divisionName ((float) value);

    if (fx == fxReverse && name == "Pieces")
        return juce::String (1 + (int) (value * 7.0));

    if (fx == fxHarmony && name == "Key")
    {
        static const char* keys[] = { "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B" };
        return keys[juce::jlimit (0, 11, (int) (value * 11.0 + 0.5))];
    }
    if (fx == fxHarmony && name == "Scale")  return value < 0.5 ? "Major" : "Minor";

    if (fx == fxRobot && name == "Note")
    {
        static const char* names[] = { "A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#" };
        const int semi = (int) (value * 24.0 + 0.5);
        return juce::String (names[semi % 12]) + juce::String (1 + semi / 12);
    }

    if (fx == fxShift && (name == "From" || name == "To"))
    {
        const int semis = (int) std::round ((value - 0.5) * 24.0);
        return (semis > 0 ? "+" : "") + juce::String (semis) + " st";
    }
    if (fx == fxDrop && name == "Amount")
        return juce::String (-(int) std::round (5.0 + value * 7.0)) + " st";

    if (fx == fxMute && (name == "In" || name == "Out"))
        return juce::String (juce::roundToInt (0.5 + value * 120.0)) + " ms";
    if (fx == fxMute && name == "Floor")
        return juce::String (juce::roundToInt (-60.0 + value * 54.0)) + " dB";

    if (name == "Low cut" || name == "High cut" || name == "Tone"
     || name == "Formant" || name == "Air")
    {
        // a rough reading, enough to know where you are
        const float hz = 120.0f + (float) value * 7000.0f;
        return hz >= 1000.0f ? juce::String (hz / 1000.0f, 1) + " k"
                             : juce::String (juce::roundToInt (hz)) + " Hz";
    }

    return juce::String ((int) std::round (value * 100.0)) + "%";
}

void Inspector::refresh()
{
    loading = true;

    const int fx = activeEffect();
    const auto& info = EffectFactory::getInfo (fx);
    const auto colour = EffectFactory::getColour (fx);

    const auto* sel = processor.getRegions().find (processor.getSelectedRegion());
    const RegionParams& values = sel != nullptr ? sel->params : pending;

    for (int i = 0; i < numRegionParams; ++i)
    {
        auto& k = *knobs[(size_t) i];
        const bool used = juce::String (info.paramNames[(size_t) i]) != "—";

        k.setLabel (info.paramNames[(size_t) i]);
        k.setTint (colour);
        k.setValue (values[(size_t) i], juce::dontSendNotification);
        k.setEnabled (used);
        k.setInterceptsMouseClicks (used, used);
    }

    loading = false;
    repaint();
}

void Inspector::resized()
{
    auto r = getLocalBounds().reduced (10, 6).withTrimmedTop (14);
    const int w = r.getWidth() / numRegionParams;
    for (int i = 0; i < numRegionParams; ++i)
        knobs[(size_t) i]->setBounds (r.removeFromLeft (w).reduced (3, 0));
}

void Inspector::paint (juce::Graphics& g)
{
    Theme::fillPanel (g, getLocalBounds().toFloat(), Theme::panel, 6.0f);

    const int fx = activeEffect();
    const auto& info = EffectFactory::getInfo (fx);
    const bool onRegion = processor.getRegions().find (processor.getSelectedRegion()) != nullptr;

    g.setColour (EffectFactory::getColour (fx));
    g.setFont (Theme::text (9.5f, true));
    g.drawText (juce::String (info.name).toUpperCase(), 14, 5, 200, 14, juce::Justification::centredLeft, false);

    g.setColour (Theme::textLo);
    g.setFont (Theme::text (9.5f));
    g.drawText (onRegion ? "selected region" : "defaults for the next region",
                getLocalBounds().withTrimmedRight (14).withHeight (19).withTrimmedTop (5),
                juce::Justification::centredRight, false);
}

} // namespace pastel
