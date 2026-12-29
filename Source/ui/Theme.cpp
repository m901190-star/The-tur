#include "Theme.h"

namespace pastel
{

juce::Font Theme::text (float height, bool semibold)
{
    auto options = juce::FontOptions{}.withHeight (height);
    auto f = juce::Font (options);
    return semibold ? f.boldened() : f;
}

void Theme::fillPanel (juce::Graphics& g, juce::Rectangle<float> r, juce::Colour c, float radius)
{
    g.setColour (c);
    g.fillRoundedRectangle (r, radius);
}

void Theme::outline (juce::Graphics& g, juce::Rectangle<float> r, juce::Colour c,
                     float radius, float thickness)
{
    g.setColour (c);
    g.drawRoundedRectangle (r.reduced (thickness * 0.5f), radius, thickness);
}

PastelLookAndFeel::PastelLookAndFeel()
{
    setColour (juce::ResizableWindow::backgroundColourId, Theme::background);
    setColour (juce::Label::textColourId,                 Theme::textHi);
    setColour (juce::TooltipWindow::backgroundColourId,   Theme::panel);
    setColour (juce::TooltipWindow::textColourId,         Theme::textHi);
    setColour (juce::TooltipWindow::outlineColourId,      Theme::line);
}

} // namespace pastel
