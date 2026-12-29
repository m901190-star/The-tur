#include "PaletteRail.h"
#include "../dsp/effects/EffectFactory.h"

namespace pastel
{

static constexpr float rowHeight = 40.0f;

PaletteRail::PaletteRail (PastelProcessor& p) : processor (p)
{
    setMouseCursor (juce::MouseCursor::PointingHandCursor);
}

juce::Rectangle<float> PaletteRail::rowBounds (int index) const
{
    return { 0.0f, 8.0f + rowHeight * index, (float) getWidth(), rowHeight };
}

int PaletteRail::rowAt (int y) const
{
    const int i = (int) (((float) y - 8.0f) / rowHeight);
    return juce::isPositiveAndBelow (i, EffectFactory::getNumEffects()) ? i : -1;
}

void PaletteRail::paint (juce::Graphics& g)
{
    Ink::paintPaper (g, getLocalBounds(), Ink::paperDark, 1717);

    const int selected = processor.getSelectedEffect();
    juce::Random tilts (77);

    for (int i = 0; i < EffectFactory::getNumEffects(); ++i)
    {
        const auto& info = EffectFactory::getInfo (i);
        const auto  col  = EffectFactory::getColour (i);
        auto row = rowBounds (i).reduced (7.0f, 2.0f);

        juce::Graphics::ScopedSaveState save (g);
        g.addTransform (juce::AffineTransform::rotation ((tilts.nextFloat() - 0.5f) * 0.012f,
                                                         row.getCentreX(), row.getCentreY()));

        if (i == selected)
        {
            // a marker swipe, heavier at the edges where the felt lingers
            juce::ColourGradient swipe (col.withAlpha (0.30f), 0.0f, row.getY(),
                                        col.withAlpha (0.26f), 0.0f, row.getBottom(), false);
            swipe.addColour (0.18, col.withAlpha (0.78f));
            swipe.addColour (0.55, col.withAlpha (0.60f));
            swipe.addColour (0.88, col.withAlpha (0.84f));
            g.setGradientFill (swipe);
            g.fillPath (Ink::roughRectangle (row, 2.6f, i * 97 + 5));
        }
        else if (i == hovered)
        {
            g.setColour (Ink::ink.withAlpha (0.05f));
            g.fillRect (row);
        }

        auto chip = row.removeFromLeft (26.0f).withSizeKeepingCentre (15.0f, 15.0f);
        g.setColour (col);
        g.fillPath (Ink::roughRectangle (chip, 1.0f, i * 31 + 2));
        g.setColour (Ink::ink);
        g.strokePath (Ink::roughRectangle (chip, 1.0f, i * 31 + 2), juce::PathStrokeType (1.6f));

        g.setColour (Ink::ink);
        g.setFont (Ink::titleFont (13.0f));
        g.drawText (info.name, row.removeFromTop (row.getHeight() * 0.56f).withTrimmedLeft (3.0f),
                    juce::Justification::bottomLeft, false);

        g.setColour (Ink::ink.withAlpha (0.62f));
        g.setFont (Ink::monoFont (9.5f));
        g.drawText (info.blurb, row.withTrimmedLeft (3.0f), juce::Justification::topLeft, false);
    }

    g.setColour (Ink::ink);
    g.fillRect (getWidth() - 2, 0, 2, getHeight());
}

void PaletteRail::mouseDown (const juce::MouseEvent& e)
{
    const int i = rowAt (e.y);
    if (i < 0) return;

    processor.setSelectedEffect (i);

    // Picking a colour means you are about to paint with it: it loads the
    // brush and lets go of whatever region was selected. Repainting an
    // existing region is a deliberate act — double-click the colour.
    if (e.getNumberOfClicks() >= 2)
    {
        if (const int rid = processor.getSelectedRegion(); rid != 0)
        {
            processor.getRegions().setEffect (rid, i);
            const auto& info = EffectFactory::getInfo (i);
            for (int p = 0; p < numRegionParams; ++p)
                processor.getRegions().setParam (rid, p, info.defaults[(size_t) p]);
        }
    }
    else
    {
        processor.setSelectedRegion (0);
    }

    if (onEffectChosen) onEffectChosen();
    repaint();
}

void PaletteRail::mouseMove (const juce::MouseEvent& e)
{
    const int i = rowAt (e.y);
    if (i != hovered) { hovered = i; repaint(); }
}

void PaletteRail::mouseExit (const juce::MouseEvent&)
{
    if (hovered != -1) { hovered = -1; repaint(); }
}

} // namespace pastel
