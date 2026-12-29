#include "PaletteRail.h"
#include "RegionRenderer.h"
#include "../dsp/effects/EffectFactory.h"

namespace pastel
{

static constexpr float headerH = 24.0f;
static constexpr float rowH    = 31.0f;
static constexpr float previewH = 46.0f;

PaletteRail::PaletteRail (PastelProcessor& p) : processor (p) { startTimerHz (30); }

juce::Rectangle<float> PaletteRail::rowBounds (int index) const
{
    return { 6.0f, headerH + index * rowH, (float) getWidth() - 12.0f, rowH - 1.0f };
}

int PaletteRail::rowAt (juce::Point<float> p) const
{
    const int i = (int) std::floor ((p.y - headerH) / rowH);
    return (i >= 0 && i < EffectFactory::getNumEffects()) ? i : -1;
}

void PaletteRail::timerCallback()
{
    const float target = hovered >= 0 ? 1.0f : 0.0f;
    if (std::abs (previewFade - target) > 0.01f)
    {
        previewFade += (target - previewFade) * 0.28f;
        repaint();
    }
}

void PaletteRail::paint (juce::Graphics& g)
{
    g.setColour (Theme::textLo);
    g.setFont (Theme::text (9.5f, true));
    g.drawText ("EFFECTS", 10, 0, getWidth() - 20, (int) headerH,
                juce::Justification::centredLeft, false);

    const int brush    = processor.getSelectedEffect();
    const auto* sel    = processor.getRegions().find (processor.getSelectedRegion());
    const int selectedFx = sel != nullptr ? sel->effectId : -1;

    for (int i = 0; i < EffectFactory::getNumEffects(); ++i)
    {
        const auto& info = EffectFactory::getInfo (i);
        const auto colour = EffectFactory::getColour (i);
        auto r = rowBounds (i);

        if (i == brush)
        {
            Theme::fillPanel (g, r, colour.withAlpha (0.16f), 4.0f);
            g.setColour (colour);
            g.fillRoundedRectangle (r.getX(), r.getY() + 5.0f, 2.5f, r.getHeight() - 10.0f, 1.25f);
        }
        else if (i == hovered)
        {
            Theme::fillPanel (g, r, juce::Colour (0x12FFFFFF), 4.0f);
        }

        g.setColour (colour);
        g.fillEllipse (r.getX() + 11.0f, r.getCentreY() - 3.5f, 7.0f, 7.0f);

        g.setColour (i == brush ? Theme::textHi : Theme::textMid);
        g.setFont (Theme::text (11.5f, i == brush));
        g.drawText (info.name, r.withTrimmedLeft (26.0f).withTrimmedRight (18.0f),
                    juce::Justification::centredLeft, false);

        // a tick against the effect the selected region is running
        if (i == selectedFx)
        {
            // a ring, not a glyph: the embedded font has no bullet
            g.setColour (colour.withAlpha (0.8f));
            g.drawEllipse (r.getRight() - 15.0f, r.getCentreY() - 3.5f, 7.0f, 7.0f, 1.3f);
        }
    }

    // the thumbnail: what this effect does to a voice
    if (previewFade > 0.02f && hovered >= 0)
    {
        // sits just under the row it belongs to, so the eye does not travel
        const float wanted = rowBounds (hovered).getBottom() + 3.0f;
        const float y = juce::jlimit (headerH, juce::jmax (headerH, (float) getHeight() - previewH - 4.0f),
                                      wanted);
        auto box = juce::Rectangle<float> (6.0f, y, (float) getWidth() - 12.0f, previewH);
        juce::Graphics::ScopedSaveState save (g);
        g.setOpacity (previewFade);

        Theme::fillPanel (g, box, Theme::display, 4.0f);
        Theme::outline  (g, box, Theme::line, 4.0f);

        auto label = box.removeFromBottom (14.0f).reduced (6.0f, 0.0f);
        RegionRenderer::paintPreview (g, hovered, box.reduced (4.0f, 3.0f));

        g.setColour (Theme::textLo);
        g.setFont (Theme::text (9.0f));
        g.drawText (EffectFactory::getInfo (hovered).blurb, label,
                    juce::Justification::centredLeft, false);
    }
}

void PaletteRail::mouseDown (const juce::MouseEvent& e)
{
    const int row = rowAt (e.position);
    if (row < 0) return;

    // one click loads the brush and lets go of the region, so picking a
    // colour never silently repaints what is already on the display
    processor.setSelectedEffect (row);
    processor.setSelectedRegion (-1);
    if (onSelectionChanged) onSelectionChanged();
    repaint();
}

void PaletteRail::mouseDoubleClick (const juce::MouseEvent& e)
{
    const int row = rowAt (e.position);
    if (row < 0) return;

    if (const auto* sel = processor.getRegions().find (processor.getSelectedRegion()))
    {
        processor.getRegions().setEffect (sel->id, row);
        processor.setSelectedEffect (row);
        if (onSelectionChanged) onSelectionChanged();
        repaint();
    }
}

void PaletteRail::mouseMove (const juce::MouseEvent& e)
{
    const int row = rowAt (e.position);
    if (row != hovered) { hovered = row; repaint(); }
}

void PaletteRail::mouseExit (const juce::MouseEvent&) { hovered = -1; repaint(); }

} // namespace pastel
