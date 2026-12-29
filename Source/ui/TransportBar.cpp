#include "TransportBar.h"
#include "../dsp/effects/EffectFactory.h"

namespace pastel
{

TransportBar::TransportBar (PastelProcessor& p) : processor (p)
{
    capture.setDot (true);
    capture.onClick = [this]
    {
        processor.setCapturing (! processor.isCapturing());
        repaint();
    };

    clearTake.onClick = [this] { processor.clearCapture(); };

    clearAll.onClick = [this]
    {
        processor.getRegions().clear();
        processor.setSelectedRegion (-1);
        if (onRegionsCleared) onRegionsCleared();
    };

    for (auto* b : { &capture, &clearTake, &clearAll })
        addAndMakeVisible (*b);

    startTimerHz (12);
}

void TransportBar::timerCallback()
{
    const bool armed = processor.isCapturing();
    capture.setButtonText (armed ? (processor.isPlaying() ? "Recording" : "Armed") : "Capture");
    capture.setStyle (armed ? FlatButton::record : FlatButton::normal);
    repaint();
}

void TransportBar::resized()
{
    auto r = getLocalBounds().reduced (10, 7);
    capture  .setBounds (r.removeFromLeft (104));
    r.removeFromLeft (8);
    clearTake.setBounds (r.removeFromLeft (84));
    r.removeFromLeft (6);
    clearAll .setBounds (r.removeFromLeft (74));
}

void TransportBar::paint (juce::Graphics& g)
{
    const int n = (int) processor.getRegions().getAll().size();
    const auto text = juce::String (processor.getBpm(), 1) + " BPM"
                    + juce::String::fromUTF8 ("  \xc2\xb7  ")
                    + juce::String ((int) std::round (processor.getWindowPpq() / 4.0)) + " bars"
                    + juce::String::fromUTF8 ("  \xc2\xb7  ")
                    + juce::String (n) + (n == 1 ? " region" : " regions");

    g.setColour (Theme::textLo);
    g.setFont (Theme::text (10.5f));
    g.drawText (text, getLocalBounds().withTrimmedLeft (296).withTrimmedRight (14),
                juce::Justification::centredLeft, false);

    g.setColour (processor.isPlaying() ? juce::Colour (0xff30D158) : juce::Colour (0xff3A3A40));
    g.fillEllipse ((float) getWidth() - 86.0f, getHeight() * 0.5f - 3.0f, 6.0f, 6.0f);
    g.setColour (Theme::textLo);
    g.setFont (Theme::text (10.0f));
    g.drawText (processor.isPlaying() ? "rolling" : "stopped",
                getLocalBounds().withTrimmedRight (12), juce::Justification::centredRight, false);
}

} // namespace pastel
