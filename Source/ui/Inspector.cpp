#include "Inspector.h"
#include "../dsp/effects/EffectFactory.h"

namespace pastel
{

Inspector::Inspector (PastelProcessor& p) : processor (p)
{
    for (int i = 0; i < numRegionParams; ++i)
    {
        auto k = std::make_unique<BrushKnob> ("—");
        k->onValueChange = [this, i]
        {
            if (const int rid = processor.getSelectedRegion(); rid != 0)
                processor.getRegions().setParam (rid, i, (float) knobs[(size_t) i]->getValue());
        };
        addAndMakeVisible (*k);
        knobs[(size_t) i] = std::move (k);
    }

    addAndMakeVisible (audition);
    addAndMakeVisible (deleteBtn);

    deleteBtn.onClick = [this]
    {
        if (const int rid = processor.getSelectedRegion(); rid != 0)
        {
            processor.getRegions().remove (rid);
            processor.setSelectedRegion (0);
            refresh();
            if (auto* parent = getParentComponent()) parent->repaint();
        }
    };

    refresh();
}

void Inspector::refresh()
{
    const int rid = processor.getSelectedRegion();
    const auto* region = rid != 0 ? processor.getRegions().find (rid) : nullptr;
    const int effectId = region != nullptr ? region->effectId : processor.getSelectedEffect();

    const auto& info = EffectFactory::getInfo (effectId);
    const auto  col  = EffectFactory::getColour (effectId);

    for (int i = 0; i < numRegionParams; ++i)
    {
        auto& k = *knobs[(size_t) i];
        k.setLabel (info.paramNames[i]);
        k.setTint (col);
        k.setEnabled (region != nullptr);
        k.setValue (region != nullptr ? region->params[(size_t) i] : info.defaults[(size_t) i],
                    juce::dontSendNotification);

        // the rhythmic effects show a note value, not a percentage
        const bool isDivision = (effectId == fxChop || effectId == fxStutter) && i == 0;
        k.formatValue = isDivision
            ? std::function<juce::String (double)> ([] (double v) { return divisionName ((float) v); })
            : std::function<juce::String (double)> ([] (double v) { return juce::String ((int) std::round (v * 100.0)) + "%"; });
    }

    audition.setEnabled (region != nullptr);
    deleteBtn.setEnabled (region != nullptr);
    shownEffect = effectId;
    repaint();
}

void Inspector::paint (juce::Graphics& g)
{
    Ink::paintPaper (g, getLocalBounds(), Ink::paperDark, 909);
    g.setColour (Ink::ink);
    g.fillRect (0, 0, getWidth(), 2);

    const auto& info = EffectFactory::getInfo (juce::jmax (0, shownEffect));
    const auto  col  = EffectFactory::getColour (juce::jmax (0, shownEffect));
    const int   rid  = processor.getSelectedRegion();
    const auto* region = rid != 0 ? processor.getRegions().find (rid) : nullptr;

    auto card = getLocalBounds().toFloat().reduced (14.0f, 12.0f).removeFromLeft (170.0f);

    juce::Graphics::ScopedSaveState save (g);
    g.addTransform (juce::AffineTransform::rotation (-0.014f, card.getCentreX(), card.getCentreY()));
    Ink::stamp (g, card, region != nullptr ? col : col.withAlpha (0.28f), Ink::ink, 5150, 1.8f);

    auto text = card.reduced (14.0f, 11.0f);
    g.setColour (Ink::ink);
    g.setFont (Ink::titleFont (20.0f));
    g.drawText (info.name, text.removeFromTop (22.0f), juce::Justification::topLeft, false);

    g.setColour (Ink::ink.withAlpha (0.72f));
    g.setFont (Ink::labelFont (11.5f));
    g.drawText (info.blurb, text.removeFromTop (16.0f), juce::Justification::topLeft, false);

    g.setColour (Ink::ink.withAlpha (0.55f));
    g.setFont (Ink::monoFont (9.0f));
    g.drawText (region != nullptr
                  ? juce::String (region->startPpq / 4.0 + 1.0, 2) + " – " + juce::String (region->endPpq / 4.0 + 1.0, 2) + " bars"
                  : juce::String ("paint a stroke to start"),
                text, juce::Justification::bottomLeft, false);
}

void Inspector::resized()
{
    auto area = getLocalBounds().reduced (14, 12);
    area.removeFromLeft (170 + 18);

    auto right = area.removeFromRight (132);
    audition.setBounds (right.removeFromTop (30));
    right.removeFromTop (8);
    deleteBtn.setBounds (right.removeFromTop (30));

    area.removeFromRight (16);
    const int each = juce::jmax (40, area.getWidth() / numRegionParams);
    for (int i = 0; i < numRegionParams; ++i)
        knobs[(size_t) i]->setBounds (area.removeFromLeft (each).reduced (4, 0));
}

} // namespace pastel
